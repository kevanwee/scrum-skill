# Harbour Street Legal Clinic

An appointment-request system for a free legal advice clinic.

## Requirements

- Python 3.9 or later
- Flask — install with `pip install flask`

## How to start

```
python app.py
```

The terminal will print the local address and your LAN address, for example:

```
Harbour Street Legal Clinic is running at http://localhost:5000 — on the local network use http://192.168.1.42:5000
```

Clients on the same Wi-Fi can use the LAN address to request appointments from their phones.

If port 5000 is already in use, start on a different port:

```
python app.py --port 5001
```

The database file `clinic.db` is created automatically on first run with seed data. No manual setup is needed.

## Optional: public tunnel for advance booking

To allow clients to book from outside the clinic's local network (for example, in the days before a clinic evening), you can open a free public tunnel using only SSH — no account or extra software needed:

```
ssh -R 80:localhost:5000 localhost.run
```

The command will print a public URL that you can share with clients. Leave the tunnel running between clinic days so advance booking is possible. Close it after the final clinic evening of the week.
