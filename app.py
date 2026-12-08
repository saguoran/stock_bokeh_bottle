from bottle import route, run, template, request, get, post, static_file, default_app, debug, response, app
# import a_missing_dates_bokeh_macd
# from bokeh.resources import CDN
# from bokeh.embed import file_html

debug(True)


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



    @route('/my_ip')
    def show_ip():
        ip = request.environ.get('REMOTE_ADDR')
        # or ip = request.get('REMOTE_ADDR')
        # or ip = request['REMOTE_ADDR']
        return template("request.environ.get('REMOTE_ADDR') Your IP is: {{ip}}", ip=ip)
    
    return default_app()


application = create_app()  # for WSGI servers like Gunicorn, uWSGI, mod_wsgi, etc.


@get('/routes')
def get_routes():
    ip = request.environ.get('REMOTE_ADDR')
    routes = [
        {
            'method': route.method,
            'path': route.rule,
        }
        for route in application.routes
    ]
    from z_recicle import render
    return render("routes", routes=routes, ip=ip)