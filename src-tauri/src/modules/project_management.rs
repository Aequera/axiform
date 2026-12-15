//! Local project registration. Import registers a user-selected directory and never executes it.

use std::path::Path;

use chrono::Utc;
use rusqlite::OptionalExtension;
use uuid::Uuid;

use crate::{error::AppError, models::Project, modules::event_collection, AppState};

pub fn list_projects(state: &AppState) -> Result<Vec<Project>, AppError> {
    let guard = state
        .database
        .lock()
        .map_err(|_| AppError::LockUnavailable)?;
    let mut statement = guard.connection().prepare(
        "SELECT id, name, canonical_path, imported_at, last_scanned_at FROM projects ORDER BY imported_at DESC",
    )?;
    let rows = statement.query_map([], |row| {
        Ok(Project {
            id: row.get(0)?,
            name: row.get(1)?,
            canonical_path: row.get(2)?,
            imported_at: row.get(3)?,
            last_scanned_at: row.get(4)?,
        })
    })?;
    rows.collect::<Result<Vec<_>, _>>().map_err(AppError::from)
}

pub fn import_selected_project(path: &Path, state: &AppState) -> Result<Option<Project>, AppError> {
    let metadata = std::fs::symlink_metadata(path)?;
    if metadata.file_type().is_symlink() {
        return Err(AppError::SymlinkRoot);
    }
    if !metadata.is_dir() {
        return Err(AppError::NotDirectory);
    }
    let canonical = std::fs::canonicalize(path)?;
    let name = canonical
        .file_name()
        .and_then(|part| part.to_str())
        .filter(|part| !part.is_empty())
        .ok_or(AppError::InvalidName)?;
    let canonical_path = canonical.to_str().ok_or(AppError::InvalidName)?;
    let now = Utc::now().to_rfc3339();
    let project = Project {
        id: Uuid::new_v4().to_string(),
        name: name.to_owned(),
        canonical_path: canonical_path.to_owned(),
        imported_at: now.clone(),
        last_scanned_at: None,
    };

    let mut guard = state
        .database
        .lock()
        .map_err(|_| AppError::LockUnavailable)?;
    let connection = guard.connection_mut();
    let existing: Option<String> = connection
        .query_row(
            "SELECT id FROM projects WHERE canonical_path = ?1",
            [&project.canonical_path],
            |row| row.get(0),
        )
        .optional()?;
    if let Some(id) = existing {
        return get_project(connection, &id).map(Some);
    }

    let transaction = connection.transaction()?;
    transaction.execute(
        "INSERT INTO projects(id, name, canonical_path, imported_at) VALUES (?1, ?2, ?3, ?4)",
        (
            &project.id,
            &project.name,
            &project.canonical_path,
            &project.imported_at,
        ),
    )?;
    event_collection::record_project_import(&transaction, &project.id, &now)?;
    transaction.commit()?;
    Ok(Some(project))
}

fn get_project(connection: &rusqlite::Connection, id: &str) -> Result<Project, AppError> {
    connection
        .query_row(
            "SELECT id, name, canonical_path, imported_at, last_scanned_at FROM projects WHERE id = ?1",
            [id],
            |row| {
                Ok(Project {
                    id: row.get(0)?,
                    name: row.get(1)?,
                    canonical_path: row.get(2)?,
                    imported_at: row.get(3)?,
                    last_scanned_at: row.get(4)?,
                })
            },
        )
        .map_err(AppError::from)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::db::Database;
    use std::sync::Mutex;

    fn test_state() -> AppState {
        let database = Database::open_in_memory().expect("test database");
        AppState {
            database: Mutex::new(database),
        }
    }

    #[test]
    fn imports_metadata_only_and_deduplicates_canonical_paths() {
        let directory = tempfile::tempdir().expect("temp directory");
        std::fs::write(directory.path().join("private.txt"), "must not be read").expect("fixture");
        let state = test_state();
        let first = import_selected_project(directory.path(), &state)
            .expect("import")
            .expect("selected");
        let second = import_selected_project(directory.path(), &state)
            .expect("duplicate import")
            .expect("selected");
        assert_eq!(first.id, second.id);
        assert_eq!(list_projects(&state).expect("projects").len(), 1);
        let guard = state.database.lock().expect("database lock");
        let events: i64 = guard
            .connection()
            .query_row("SELECT COUNT(*) FROM audit_events", [], |row| row.get(0))
            .expect("audit event count");
        assert_eq!(events, 1);
    }

    #[cfg(unix)]
    #[test]
    fn rejects_a_selected_symlink() {
        let target = tempfile::tempdir().expect("target directory");
        let parent = tempfile::tempdir().expect("link directory");
        let link = parent.path().join("linked-project");
        std::os::unix::fs::symlink(target.path(), &link).expect("symlink");
        assert!(matches!(
            import_selected_project(&link, &test_state()),
            Err(AppError::SymlinkRoot)
        ));
    }
}
