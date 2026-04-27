import json
from connect import get_conn

conn = get_conn()
cur = conn.cursor()

# ===================== ADD CONTACT =====================
def add_contact():
    name = input("Name: ")
    email = input("Email: ")
    birthday = input("Birthday (YYYY-MM-DD): ")
    group = input("Group (Family/Work/Friend/Other): ")

    # create or get group
    cur.execute("SELECT id FROM groups WHERE name=%s", (group,))
    g = cur.fetchone()

    if g:
        gid = g[0]
    else:
        cur.execute("INSERT INTO groups(name) VALUES (%s) RETURNING id", (group,))
        gid = cur.fetchone()[0]

    # insert contact
    cur.execute("""
        INSERT INTO contacts(name, email, birthday, group_id)
        VALUES (%s, %s, %s, %s)
        RETURNING id
    """, (name, email, birthday, gid))

    contact_id = cur.fetchone()[0]

    # phone
    phone = input("Phone: ")
    ptype = input("Type (home/work/mobile): ")

    cur.execute("""
        INSERT INTO phones(contact_id, phone, type)
        VALUES (%s, %s, %s)
    """, (contact_id, phone, ptype))

    conn.commit()
    print("✅ Contact added")


# ===================== SEARCH =====================
def search(q):
    cur.execute("SELECT * FROM search_contacts(%s)", (q,))
    return cur.fetchall()


# ===================== FILTER BY GROUP (MENU VERSION) =====================
def filter_by_group_menu():
    print("""
Choose group:
1 - Family
2 - Work
3 - Friend
4 - Other
""")

    choice = input("> ")

    groups = {
        "1": "Family",
        "2": "Work",
        "3": "Friend",
        "4": "Other"
    }

    group_name = groups.get(choice)

    if not group_name:
        print("❌ Invalid group")
        return

    cur.execute("""
        SELECT c.name, c.email, c.birthday
        FROM contacts c
        JOIN groups g ON c.group_id = g.id
        WHERE g.name = %s
    """, (group_name,))

    rows = cur.fetchall()

    if not rows:
        print("No contacts found")
    else:
        for r in rows:
            print(r)


# ===================== SORT =====================
def sort_contacts(field):
    if field not in ("name", "birthday"):
        field = "name"

    cur.execute(f"""
        SELECT id, name, email, birthday
        FROM contacts
        ORDER BY {field}
    """)
    return cur.fetchall()


# ===================== PAGINATION =====================
def pagination():
    limit = 3
    offset = 0

    while True:
        cur.execute("""
            SELECT id, name, email
            FROM contacts
            ORDER BY id
            LIMIT %s OFFSET %s
        """, (limit, offset))

        rows = cur.fetchall()

        if not rows:
            print("No more data")
            break

        for r in rows:
            print(r)

        cmd = input("next / prev / quit: ")

        if cmd == "next":
            offset += limit
        elif cmd == "prev" and offset > 0:
            offset -= limit
        else:
            break


# ===================== EXPORT JSON =====================
def export_json():
    cur.execute("""
        SELECT c.name, c.email, c.birthday, g.name
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
    """)

    data = cur.fetchall()

    with open("contacts.json", "w", encoding="utf-8") as f:
        json.dump(data, f, default=str)

    print("✅ Exported")


# ===================== IMPORT JSON =====================
def import_json():
    with open("contacts.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    for c in data:
        name = c[0]

        cur.execute("SELECT id FROM contacts WHERE name=%s", (name,))
        exists = cur.fetchone()

        if exists:
            choice = input(f"{name} exists (skip/overwrite): ")
            if choice == "skip":
                continue
            cur.execute("DELETE FROM contacts WHERE name=%s", (name,))

        cur.execute("""
            INSERT INTO contacts(name, email, birthday)
            VALUES (%s, %s, %s)
        """, (c[0], c[1], c[2]))

    conn.commit()
    print("✅ Imported")


# ===================== MENU =====================
while True:
    print("""
========================
PHONEBOOK MENU
========================
1 Search contacts
2 Filter by group (menu)
3 Sort contacts
4 Pagination
5 Export JSON
6 Import JSON
7 Add contact
0 Exit
""")

    choice = input("> ")

    if choice == "1":
        print(search(input("Search: ")))

    elif choice == "2":
        filter_by_group_menu()

    elif choice == "3":
        print(sort_contacts(input("Field (name/birthday): ")))

    elif choice == "4":
        pagination()

    elif choice == "5":
        export_json()

    elif choice == "6":
        import_json()

    elif choice == "7":
        add_contact()

    elif choice == "0":
        break

    else:
        print("Invalid option")