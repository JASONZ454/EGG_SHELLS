from flask import Flask, render_template
app = Flask(__name__)

@app.route("/")
def index():
    return "Welcome to the Flask App!"

@app.route("/about")
def about():
    return render_template("about.html")
if __name__ == "__main__":
    app.run(debug=True)

@app.route("/Support")
def about():
    return render_template("Support.html")
if __name__ == "__main__":
    app.run(debug=True)




