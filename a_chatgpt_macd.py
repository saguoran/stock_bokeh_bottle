from bottle import route, response, run
from concurrent.futures import ThreadPoolExecutor
from bokeh.embed import file_html
from bokeh.resources import CDN

pool = ThreadPoolExecutor(2)
jobs = {}

def generate():
    import k_daily
    df = k_daily.main('sh.603259', years=5)
    import a_missing_dates_bokeh_macd
    return file_html(a_missing_dates_bokeh_macd.macd(df), CDN, "MACD")


@route('/chatgpt-macd')
def macd():
    import uuid
    job = str(uuid.uuid4())
    jobs[job] = pool.submit(generate)

    return f"""
    <h3 id="s">Loading data...</h3>
    <div id="chart"></div>
    <script>
    let t = setInterval(async () => {{
        let d = await (await fetch('/chatgpt-status/{job}')).json();
        if (d.html) {{
            clearInterval(t);
            document.getElementById('s').remove();
            let f = document.createElement('iframe');
            f.style = 'width:100%;height:600px;border:0';
            f.srcdoc = d.html;
            document.getElementById('chart').appendChild(f);
        }}
        if (d.error) {{
            clearInterval(t);
            document.getElementById('s').innerText = d.error;
        }}
    }}, 1000);
    </script>
    """


@route('/chatgpt-status/<job>')
def status(job):
    response.content_type = 'application/json'
    f = jobs.get(job)
    if not f or not f.done():
        return {'loading': True}
    try:
        result = {'html': f.result()}
    except Exception as e:
        result = {'error': str(e)}
    del jobs[job]
    return result

