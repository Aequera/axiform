mod commands;
mod db;
mod error;
mod models;
mod modules;

use std::sync::Mutex;

use db::Database;
use tauri::Manager;

pub(crate) struct AppState {
    pub(crate) database: Mutex<Database>,
}

pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .setup(|app| {
            let data_dir = app.path().app_data_dir()?;
            std::fs::create_dir_all(&data_dir)?;
            let database = Database::open(data_dir.join(env!("AXIFORM_DATABASE_FILE")))?;
            app.manage(AppState {
                database: Mutex::new(database),
            });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::list_projects,
            commands::choose_and_import_project
        ])
        .run(tauri::generate_context!())
        .expect("failed to run Axiform Studio desktop application");
}

#[cfg(test)]
mod tests {
    use super::db::Database;
    use rusqlite::Connection;

    #[test]
    fn migrations_create_all_shared_tables_and_record_version() {
        let connection = Connection::open_in_memory().expect("memory database");
        Database::migrate(&connection).expect("migrations apply");
        let tables: i64 = connection
            .query_row(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'",
                [],
                |row| row.get(0),
            )
            .expect("table count");
        assert_eq!(tables, 8);
        let version: i64 = connection
            .query_row("SELECT MAX(version) FROM schema_migrations", [], |row| {
                row.get(0)
            })
            .expect("migration version");
        assert_eq!(version, 1);
    }

    #[test]
    fn migration_checksum_detects_changed_applied_migration() {
        let connection = Connection::open_in_memory().expect("memory database");
        Database::migrate(&connection).expect("first migration pass");
        connection
            .execute(
                "UPDATE schema_migrations SET checksum='tampered' WHERE version=1",
                [],
            )
            .expect("alter checksum");
        assert!(Database::migrate(&connection).is_err());
    }
}
