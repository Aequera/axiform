use thiserror::Error;

#[derive(Debug, Error)]
pub enum AppError {
    #[error("database operation failed: {0}")]
    Database(#[from] rusqlite::Error),
    #[error("filesystem operation failed: {0}")]
    Filesystem(#[from] std::io::Error),
    #[error("selected path is not a directory")]
    NotDirectory,
    #[error("selected directory is a symbolic link; choose its target directly")]
    SymlinkRoot,
    #[error("selected directory has no usable name")]
    InvalidName,
    #[error("database lock is unavailable")]
    LockUnavailable,
    #[error("migration {0} checksum does not match this build")]
    MigrationChecksum(i64),
    #[error("native folder picker failed: {0}")]
    Picker(String),
}

impl serde::Serialize for AppError {
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: serde::Serializer,
    {
        serializer.serialize_str(&self.to_string())
    }
}
