# Harbour Street Legal Clinic

A Flask web application that lets members of the public request a free 30-minute legal advice appointment, and lets the clinic coordinator manage the schedule.

## Requirements

- Python 3.10 or newer
- pip

## Install

```bash
pip install -r requirements.txt
```

## Start the app

```bash
python app.py
```

The app starts at `http://0.0.0.0:5000` and seeds the database on first run. The database file `clinic.db` is created in the project root.

## Make the form reachable from home (Cloudflare tunnel)

The app runs on your local machine. To let clients submit requests from home, run a free Cloudflare tunnel in a second terminal before each clinic session. No subscription is needed, but a free Cloudflare account is required (sign up at https://www.cloudflare.com).

Install the tunnel client once:

```bash
# macOS (Homebrew)
brew install cloudflare/cloudflare/cloudflared

# Linux
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o cloudflared
chmod +x cloudflared
sudo mv cloudflared /usr/local/bin/
```

Log in once:

```bash
cloudflared tunnel login
```

Start the tunnel before each session:

```bash
cloudflared tunnel --url http://localhost:5000
```

Cloudflare prints a public HTTPS address (e.g. `https://random-words.trycloudflare.com`). Share that address with clients. The tunnel closes when you stop the command. No configuration file or paid plan is needed for this quick-tunnel approach.
