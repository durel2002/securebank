from app import create_app

app = create_app()

if __name__ == '__main__':
    # VULN: Debug mode exposes stack traces and Werkzeug debugger
    app.run(host='0.0.0.0', port=80, debug=True)
