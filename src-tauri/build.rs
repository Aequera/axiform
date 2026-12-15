fn main() {
    println!("cargo:rerun-if-changed=../branding.json");
    let brand: serde_json::Value =
        serde_json::from_str(include_str!("../branding.json")).expect("valid branding.json");
    let database_file = brand["databaseFileName"]
        .as_str()
        .expect("branding.json databaseFileName must be a string");
    println!("cargo:rustc-env=AXIFORM_DATABASE_FILE={database_file}");
    tauri_build::build()
}
