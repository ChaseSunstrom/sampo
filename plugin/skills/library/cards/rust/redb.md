---
name: redb
title: redb (Rust)
area: rust
tags: [rust, database, embedded, key-value, acid]
detect: [dep:redb]
related: [openraft, rusqlite, serde]
---
redb: an embedded, ACID key-value store in pure Rust, with typed tables and read and write transactions.

## Verify
- `cargo tree -i redb`: the crates that pull it in and the version.
- `cargo test`: write-then-read tests return the stored values after a reopen.
- `cargo clippy --all-targets -- -D warnings`: the storage code is lint-clean.

## Test first
Write a value, drop the database, reopen it and read the value back, so lost commits fail.
```rust
#[test]
fn value_survives_reopen() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("t.redb");
    const T: redb::TableDefinition<&str, u64> = redb::TableDefinition::new("counts");
    {
        let db = redb::Database::create(&path).unwrap();
        let tx = db.begin_write().unwrap();
        { let mut t = tx.open_table(T).unwrap(); t.insert("a", 7).unwrap(); }
        tx.commit().unwrap();
    }
    let db = redb::Database::open(&path).unwrap();
    let rx = db.begin_read().unwrap();
    assert_eq!(rx.open_table(T).unwrap().get("a").unwrap().unwrap().value(), 7);
}
```

## Do
- Declare each table once as a typed constant with its key and value types.
- Keep write transactions short; one long write blocks the next writer.
- Use read transactions for queries; they do not block writers and see a consistent snapshot.
- Commit explicitly and handle the error; an uncommitted transaction is rolled back on drop.
- Open one `Database` per file for the process and share it through an Arc.
- Use a schema version key so a later format change is detected at open.

## Avoid
- Opening the same file from two processes: the second open fails or corrupts state. Use one process per file.
- Holding a write transaction across network I/O: other writers wait for the whole round trip. Fetch first, then write.
- Dropping a write transaction without commit and assuming it saved: it rolled back. Check the commit result.
- Storing unbounded values in one row: large values slow every read of the table. Chunk or store a reference.
- Changing a table's key or value type without a migration: old rows fail to decode at read time. Version the table.
- Relying on the file size as a count: free pages stay allocated after deletes. Count with a query.

## Review
- [ ] Tables are typed constants.
- [ ] Write transactions are short and committed with checked results.
- [ ] One process opens each database file.
- [ ] A schema version is stored and checked at open.
