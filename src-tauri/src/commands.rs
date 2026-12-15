use std::path::PathBuf;

use tauri::{AppHandle, State};
use tauri_plugin_dialog::DialogExt;

use crate::{error::AppError, models::Project, modules::project_management, AppState};

#[tauri::command]
pub fn list_projects(state: State<'_, AppState>) -> Result<Vec<Project>, AppError> {
    project_management::list_projects(&state)
}

#[tauri::command]
pub async fn choose_and_import_project(
    app: AppHandle,
    state: State<'_, AppState>,
) -> Result<Option<Project>, AppError> {
    let Some(selected) = app.dialog().file().blocking_pick_folder() else {
        return import_dialog_selection(None, &state);
    };
    let path = selected
        .into_path()
        .map_err(|error| AppError::Picker(error.to_string()))?;
    import_dialog_selection(Some(path), &state)
}

fn import_dialog_selection(
    selected: Option<PathBuf>,
    state: &AppState,
) -> Result<Option<Project>, AppError> {
    let Some(path) = selected else {
        return Ok(None);
    };
    project_management::import_selected_project(&path, state)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::db::Database;
    use std::sync::Mutex;

    #[test]
    fn cancelling_folder_picker_does_not_register_a_project() {
        let database = Database::open_in_memory().expect("test database");
        let state = AppState {
            database: Mutex::new(database),
        };
        assert_eq!(import_dialog_selection(None, &state).expect("cancel"), None);
        assert!(project_management::list_projects(&state)
            .expect("projects")
            .is_empty());
    }
}
