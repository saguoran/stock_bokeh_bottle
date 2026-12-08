from bottle import route, run, template, request, get, post, static_file, default_app, debug
# import a_missing_dates_bokeh_macd
# from bokeh.resources import CDN
# from bokeh.embed import file_html

debug(True)

@route('/')
@route('/hello/<name>')
def greet(name='Stranger'):
    return template(
        "home",
        name=name,
    )

def create_app(db_path="app.db"):
    import z_database 
    z_database.DATABASE = db_path
    # import z_user_routes
    import z_test_routes
    import z_recicle
    # import a_chatgpt_macd
    @route("/static/<filepath:path>")
    def serve_static(filepath):
        return static_file(filepath, root="./_static")

    # @route('/macd')
    # def macd():
    #     import k_daily
    #     # call api to update data
    #     df = k_daily.main('sh.603259', years=5)  #  药明康德
    #     html = file_html(a_missing_dates_bokeh_macd.macd(df), CDN, "my plot")
    #     return html


    @route('/my_ip')
    def show_ip():
        ip = request.environ.get('REMOTE_ADDR')
        # or ip = request.get('REMOTE_ADDR')
        # or ip = request['REMOTE_ADDR']
        return template("request.environ.get('REMOTE_ADDR') Your IP is: {{ip}}", ip=ip)
    
    return default_app()


application = create_app()  # for WSGI servers like Gunicorn, uWSGI, mod_wsgi, etc.
