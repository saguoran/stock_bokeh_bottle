from bottle import route, run, template, request, get, post
import a_missing_dates_bokeh_macd
from bokeh.resources import CDN
from bokeh.embed import file_html



import a_chatgpt_macd


@route('/macd')
def macd():
    import k_daily
    # call api to update data
    df = k_daily.main('sh.603259', years=5)  #  药明康德
    html = file_html(a_missing_dates_bokeh_macd.macd(df), CDN, "my plot")
    return html

@route('/hello')
def hello():
    return "Hello World!"


@route('/')
@route('/hello/<name>')
def greet(name='Stranger'):
    return template('Hello {{name}}, how are you?', name=name)

@get('/login') # or @route('/login')
def login():
    return '''
        <form action="/login" method="POST">
            Username: <input name="username" type="text" />
            Password: <input name="password" type="password" />
            <input value="Login" type="submit" />
        </form>
    '''

@post('/login') # or @route('/login', method='POST')
def do_login():
    username = request.forms.username
    password = request.forms.password
    # if check_login(username, password):
    if username and password:
        return "<p>Your login information was correct.</p>"
    else:
        return "<p>Login failed.</p>"


@route('/my_ip')
def show_ip():
    ip = request.environ.get('REMOTE_ADDR')
    # or ip = request.get('REMOTE_ADDR')
    # or ip = request['REMOTE_ADDR']
    return template("request.environ.get('REMOTE_ADDR') Your IP is: {{ip}}", ip=ip)


# if __name__ == '__main__':
    # run(debug=True, reloader=True, )
import bottle
app = bottle.app()
