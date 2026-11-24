import numpy as np
import pandas as pd
from pathlib import Path
import logging
logger = logging.getLogger(__name__)
from bokeh.models import BoxAnnotation, Column,  CrosshairTool, Span, Tooltip,CustomJS, Label,HoverTool, Button, ColumnDataSource, LabelSet
from bokeh.events import MouseMove, MouseLeave, Tap
from bokeh.plotting import figure, show, save, output_file
from bokeh.layouts import column

def macd(df)->Column:
    COLOR_UP="crimson"
    COLOR_DOWN="limegreen"
    # prepare some data
    code = "sh.603259"
    df = df[df['date']>'2025-10-31']
    df = df.reset_index(drop=True)
    logging.info(df.shape)
    # filename = f"{code}_{Path(__file__).stem[2:]}.html"
    # logger.info(filename)
    # set output to static HTML file
    # output_file(filename=filename, title=f"{code}-Candlestick macd")

    df["date"] = pd.to_datetime(df["date"])

    inc = df['close'] > df['open']
    dec = df['open'] > df['close']

    TOOLS = "pan,wheel_zoom,box_zoom,reset,save"


    p = figure(tools=TOOLS, height=600, width=1000,
            title=code,
            background_fill_color="#efefef")
    p.xaxis.major_label_orientation = 0.8 # radians
    p.x_range.range_padding = 0.05

    # map dataframe indices to date strings and use as label overrides
    p.xaxis.major_label_overrides = {
        i: date.strftime('%m %d %y') for i, date in zip(df.index, df["date"])
    }

    # one tick per week (5 weekdays)
    p.xaxis.ticker = list(range(df.index[0], df.index[-1], 5))

    cr = p.segment(df.index, df['high'], df.index, df['low'], color="black", hover_alpha=0.2)
    vbar1 = p.vbar(df.index[dec], 0.6, df['open'][dec], df['close'][dec], color=COLOR_DOWN, hover_alpha=0.5)
    vbar2 = p.vbar(df.index[inc], 0.6, df['open'][inc], df['close'][inc], color=COLOR_UP, hover_alpha=0.5)
    p.add_tools(HoverTool(tooltips=None, renderers=[cr, vbar1, vbar2], mode='hline'))

    p.add_tools(
        CrosshairTool(line_color="gray", line_alpha=0.4),
    )
    date_strs = df["date"].dt.strftime("%m %d").tolist()   # "%b %d" works here in Python


    hsrc = ColumnDataSource(data=dict(y=[], text=[]))
    vsrc = ColumnDataSource(data=dict(x=[], text=[]))

    # Full-width / full-height lines (Bokeh 3.1+)
    p.hspan(y="y", source=hsrc, line_color="blue", line_width=1, line_dash="dashed")
    p.vspan(x="x", source=vsrc, line_color="purple", line_width=1, line_dash="dashed")

    # Labels: price pinned to the left edge, date pinned to the bottom edge
    p.add_layout(LabelSet(x=5, y="y", x_units="screen", y_units="data",
                        text="text", source=hsrc, y_offset=2,
                        text_color="blue", text_font_size="11px",
                        background_fill_color="white", background_fill_alpha=0.85))
    p.add_layout(LabelSet(x="x", y=5, x_units="data", y_units="screen",
                        text="text", source=vsrc, x_offset=3,
                        text_color="purple", text_font_size="11px",
                        background_fill_color="white", background_fill_alpha=0.85))

    click = CustomJS(args=dict(hsrc=hsrc, vsrc=vsrc, labels=date_strs), code="""
        
        const x = cb_obj.x;
        const y = cb_obj.y;
        console.log(cb_obj);

        hsrc.data = {
            y: [...hsrc.data.y, y],
            text: [...hsrc.data.text, y.toFixed(2)]
        };
        vsrc.data = {
            x: [...vsrc.data.x, x],
            text: [...vsrc.data.text, labels[Math.round(cb_obj.x)]]
        };
    """)
    p.js_on_event(Tap, click)

    clear_btn = Button(label="Clear lines", button_type="warning", width=100)
    clear_btn.js_on_click(CustomJS(args=dict(hsrc=hsrc, vsrc=vsrc), code="""
        hsrc.data = {y: [], text: []};
        vsrc.data = {x: [], text: []};
    """))



    df['ma5'] = df['close'].rolling(5).mean()
    df['ma20'] = df['close'].rolling(20).mean()
    df['ma60'] = df['close'].rolling(60).mean()

    p.line(df.index, df['ma5'], line_width=1, color='blue', alpha=0.8, legend_label='MA5')
    p.line(df.index, df['ma20'], line_width=1, color='orange', alpha=0.8, legend_label='MA20')
    p.line(df.index, df['ma60'], line_width=1, color='green', alpha=0.8, legend_label='MA60')



    return column(clear_btn, p)