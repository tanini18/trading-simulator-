"""
launch.py — Mac Desktop App Launcher
======================================
This file turns TradeLearn into a native Mac .app window.
It uses PyWebView to wrap the Flask server inside a native Mac window.

How it works:
  1. Starts Flask in a background thread (silently, no Terminal window)
  2. Waits for Flask to be ready
  3. Opens a native Mac window showing the app
  4. When you close the window, everything stops cleanly

To run:        python3 launch.py
To build .app: pyinstaller launch.spec (see BUILD.md)
"""

import threading
import time
import webbrowser
import sys
import os

# Make sure Python can find our app files
sys.path.insert(0, os.path.dirname(__file__))


def start_flask():
    """Runs Flask in a background thread so it doesn't block the window."""
    from app import app
    # use_reloader=False is REQUIRED when running in a thread
    app.run(port=5000, debug=False, use_reloader=False, threaded=True)


def wait_for_flask(timeout=10):
    """Waits until Flask is accepting connections."""
    import urllib.request
    start = time.time()
    while time.time() - start < timeout:
        try:
            urllib.request.urlopen("http://127.0.0.1:5000")
            return True
        except Exception:
            time.sleep(0.2)
    return False


def main():
    # Start Flask server in background
    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()

    print("⏳ Starting TradeLearn...")

    # Try to use PyWebView for a native window
    try:
        import webview  # pip install pywebview

        if not wait_for_flask():
            print("❌ Flask failed to start")
            sys.exit(1)

        print("✅ Opening TradeLearn window...")

        # Create native Mac window
        window = webview.create_window(
            title    = "TradeLearn — Intraday Simulator",
            url      = "http://127.0.0.1:5000",
            width    = 1400,
            height   = 860,
            min_size = (1024, 700),
            # On Mac this creates a proper native window with traffic lights
        )
        webview.start(debug=False)

    except ImportError:
        # PyWebView not installed — fall back to opening in browser
        print("ℹ️  PyWebView not found — opening in browser instead.")
        print("   To get a native window: pip install pywebview")
        if wait_for_flask():
            webbrowser.open("http://127.0.0.1:5000")
            print("✅ TradeLearn is running at http://127.0.0.1:5000")
            print("   Press Ctrl+C to stop.")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n👋 TradeLearn stopped.")


if __name__ == "__main__":
    main()
