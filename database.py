"""Database layer for PC Checklist App."""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS equipments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            serial TEXT NOT NULL,
            assigned_user TEXT NOT NULL DEFAULT '',
            os_type TEXT NOT NULL DEFAULT '',
            os_version TEXT NOT NULL DEFAULT '',
            technician TEXT NOT NULL DEFAULT '',
            notes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS checklist_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            item TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            notes TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (equipment_id) REFERENCES equipments(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_items_equipment ON checklist_items(equipment_id);
        CREATE INDEX IF NOT EXISTS idx_equipments_name ON equipments(name);
        CREATE INDEX IF NOT EXISTS idx_equipments_serial ON equipments(serial);
    """)
    conn.commit()
    conn.close()


def create_equipment(data: dict) -> dict:
    conn = get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO equipments (name, serial, assigned_user, os_type,
            os_version, technician, notes, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (data["name"], data["serial"], data.get("assigned_user", ""),
          data.get("os_type", ""), data.get("os_version", ""),
          data.get("technician", ""), data.get("notes", ""), now, now))
    eq_id = cursor.lastrowid

    for item in data.get("items", []):
        cursor.execute("""
            INSERT INTO checklist_items (equipment_id, category, item, status, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (eq_id, item["category"], item["item"],
              item.get("status", "pending"), item.get("notes", "")))

    conn.commit()
    conn.close()
    return get_equipment(eq_id)


def update_equipment(eq_id: int, data: dict) -> dict | None:
    conn = get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE equipments SET name=?, serial=?, assigned_user=?, os_type=?,
            os_version=?, technician=?, notes=?, updated_at=?
        WHERE id=?
    """, (data["name"], data["serial"], data.get("assigned_user", ""),
          data.get("os_type", ""), data.get("os_version", ""),
          data.get("technician", ""), data.get("notes", ""), now, eq_id))

    if cursor.rowcount == 0:
        conn.close()
        return None

    if "items" in data:
        cursor.execute("DELETE FROM checklist_items WHERE equipment_id=?", (eq_id,))
        for item in data["items"]:
            cursor.execute("""
                INSERT INTO checklist_items (equipment_id, category, item, status, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (eq_id, item["category"], item["item"],
                  item.get("status", "pending"), item.get("notes", "")))

    conn.commit()
    conn.close()
    return get_equipment(eq_id)


def get_equipment(eq_id: int) -> dict | None:
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM equipments WHERE id=?", (eq_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None
    eq = dict(row)
    cursor.execute("SELECT * FROM checklist_items WHERE equipment_id=? ORDER BY id", (eq_id,))
    eq["items"] = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return eq


def list_equipments(search: str = "") -> list[dict]:
    conn = get_conn()
    cursor = conn.cursor()
    if search:
        like = f"%{search}%"
        cursor.execute("""
            SELECT e.*,
                (SELECT COUNT(*) FROM checklist_items ci WHERE ci.equipment_id = e.id) as total_items,
                (SELECT COUNT(*) FROM checklist_items ci WHERE ci.equipment_id = e.id AND ci.status = 'ok') as ok_items,
                (SELECT COUNT(*) FROM checklist_items ci WHERE ci.equipment_id = e.id AND ci.status = 'pending') as pending_items
            FROM equipments e
            WHERE e.name LIKE ? OR e.serial LIKE ? OR e.assigned_user LIKE ? OR e.technician LIKE ?
            ORDER BY e.created_at DESC
        """, (like, like, like, like))
    else:
        cursor.execute("""
            SELECT e.*,
                (SELECT COUNT(*) FROM checklist_items ci WHERE ci.equipment_id = e.id) as total_items,
                (SELECT COUNT(*) FROM checklist_items ci WHERE ci.equipment_id = e.id AND ci.status = 'ok') as ok_items,
                (SELECT COUNT(*) FROM checklist_items ci WHERE ci.equipment_id = e.id AND ci.status = 'pending') as pending_items
            FROM equipments e
            ORDER BY e.created_at DESC
        """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_equipment(eq_id: int) -> bool:
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM equipments WHERE id=?", (eq_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted
