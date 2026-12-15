from pathlib import Path
from math import pi, sin, cos
from html import escape
import pandas as pd
from bokeh.models import (ColumnDataSource, HoverTool,
                          LinearAxis, NumeralTickFormatter, Range1d, Span)
from bokeh.plotting import figure
import streamlit as st
from streamlit_bokeh import streamlit_bokeh

st.set_page_config(page_title='Superstore Dashboard', layout='wide')

@st.cache_data
def load_data():
    path = Path(__file__).with_name('Superstore.csv')
    try:
        df = pd.read_csv(path, encoding='utf-8-sig')
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding='latin1')
    df = df.dropna(subset=['Profit','Sales','Order Date']).copy()
    dates = pd.to_datetime(df['Order Date'])
    df['Year'], df['Month'] = dates.dt.year.astype(str), dates.dt.month
    return df

df = load_data()
keys = ['Year','Region','Segment','Category']
colors = ['#103764','#3287da','#69bde9','#126d94','#2059a4','#8bcafa','#b5def8',
          '#16487d','#339fc4','#5c80bf','#146eae','#89b3e5','#214983','#479ae4',
          '#0b5479','#4273aa','#83d3ee']
subs = sorted(df['Sub-Category'].unique())
ink = '#233f5c'
card = dict(background='white', border='1px solid #c6d9eb', **{'border-radius':'11px','overflow':'hidden'})
name = 'Superstore Business Performance Overview'
st.html("""<style>
.stMainBlockContainer {padding:3.8rem 2% 2rem;max-width:1650px}
[data-testid=stVerticalBlock]{gap:0.65rem}
.dashboard-title{display:flex;align-items:center;justify-content:center;
width:100%;min-height:60px;box-sizing:border-box;margin:0;padding:8px 12px;
background:linear-gradient(108deg,#092c56,#125498 58%,#0875a5);border-radius:10px;color:white;text-align:center;font:bold clamp(16px,2vw,26px)/1.2 Arial,sans-serif}
.metrics {display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;width:100%;}
.metric {box-sizing:border-box;min-width:0;height:78px;display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:4px;padding:6px 3px;text-align:center;
  border:1px solid #c6d9eb;border-radius:11px;background:linear-gradient(180deg,white,#f5faff);color:#425f7b;
  font:600 clamp(11px,1vw,14px)/17px Arial,sans-serif;}
.metric strong {color:#103e71;font:bold clamp(18px,2vw,28px)/1.12 Arial,sans-serif;
  font-variant-numeric:tabular-nums;white-space:nowrap;}
@media(max-width:800px){.metrics{gap:5px}.metric span{display:grid;align-items:center;height:28px;line-height:14px}}
@media(max-width:630px){.metrics{grid-template-columns:repeat(6,minmax(0,1fr))}.metric{grid-column:span 2;height:65px}.metric:nth-child(n+4){grid-column:span 3}}
</style>""")
st.html(f'<div class="dashboard-title">{name}</div>')
options = {key: sorted(df[key].dropna().unique().tolist()) for key in keys}

def reset():
    for key in keys:
        st.session_state[key] = []

controls = st.columns([1,1,1.25,1.25,.85], vertical_alignment='bottom')
selection = {}
for col, key in zip(controls, keys):
    selection[key] = col.multiselect('Years' if key=='Year' else key, options[key], key=key, placeholder='All')
controls[-1].button('Reset Filters', on_click=reset, type='primary', width='stretch')

def chart(title,w,h,**kwargs):
    p = figure(width=w,height=h,margin=0,title=title,toolbar_location=None,tools='',
               outline_line_color=None,min_border=9,styles=card,**kwargs)
    p.title.align='center'
    p.title.text_font_size='13px'
    p.title.text_color=ink
    p.title.standoff=6
    p.axis.major_label_text_font_size='11px'
    p.axis.major_label_text_color=ink
    p.axis.axis_line_color='#c4d9eb'
    p.axis.major_tick_line_color=p.axis.minor_tick_line_color=None
    p.grid.grid_line_color=None
    return p


def legend(p,position):
    lg=p.legend[0]
    lg.label_text_color=ink
    lg.border_line_color=None
    lg.label_text_font_size='11px'
    lg.glyph_width=14
    lg.glyph_height=13
    lg.padding=2
    lg.spacing=6
    lg.orientation='horizontal' if position=='below' else 'vertical'
    lg.location='center'
    p.add_layout(lg,position)


def money():
    return NumeralTickFormatter(format='$0.[0]a')


def scale(r,values):
    r.start=min([0]+list(values))*1.24
    r.end=max([0]+list(values))*1.22 or 1


years=options['Year']
annual=ColumnDataSource(dict(year=[],sales=[],profit=[]))
a=chart('Annual Sales and Profit Comparison',440,211,x_range=list(years),y_range=Range1d(0,1))
a.extra_y_ranges={'profit':Range1d(0,1)}
a.add_layout(LinearAxis(y_range_name='profit',formatter=money()),'right')
a.yaxis[0].formatter=money()
bar=a.vbar(x='year',top='sales',width=.55,source=annual,color=colors[1],legend_label='Sales')
a.line('year','profit',source=annual,y_range_name='profit',color=colors[0],line_width=3,legend_label='Profit')
a.scatter('year','profit',source=annual,y_range_name='profit',color=colors[0],size=6)
a.add_tools(HoverTool(renderers=[bar],tooltips=[('Year','@year'),('Sales','$@sales{0,0.00}'),('Profit','$@profit{0,0.00}')]))
legend(a,'below')
months='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
t=chart('Sales Trend',590,211,x_range=months)
t.yaxis.formatter=money()
trends={}
for i,y in enumerate(years):
    s=ColumnDataSource(dict(month=months,value=[0]*12))
    trends[y]=s
    line=t.line('month','value',source=s,color=colors[i%len(colors)],line_width=2,legend_label=y)
    t.add_tools(HoverTool(renderers=[line],tooltips=[(y+' · @month','$@value{0,0.00}')],line_policy='nearest'))
legend(t,'right')
stack=ColumnDataSource(dict(cat=[],sub=[],left=[],right=[],value=[],color=[]))
b=chart('Profit Breakdown by Sub-Category and Category',815,189,y_range=list(options['Category']))
b.hbar(y='cat',left='left',right='right',height=.52,source=stack,color='color')
b.xaxis.formatter=money()
b.add_layout(Span(location=0,dimension='height',line_color='#718faa',line_width=1))
b.add_tools(HoverTool(tooltips=[('Category','@cat'),('Sub-category','@sub'),('Profit','$@value{0,0.00}')]))
key_html=''.join(f'<span><b style="color:{colors[i%len(colors)]}">■</b> {escape(v)}</span>' for i,v in enumerate(subs))


def columns(title,key,palette):
    p=chart(title,393,201,x_range=sorted(df[key].unique()),y_range=Range1d(0,1))
    s=ColumnDataSource(dict(label=[],value=[],text=[],color=[]))
    p.vbar(x='label',top='value',width=.56,color='color',source=s)
    p.text(x='label',y='value',text='text',source=s,text_align='center',text_font_size='11px',y_offset=-4,text_color=ink)
    p.yaxis.formatter=money()
    p.add_tools(HoverTool(tooltips=[(key,'@label'),('USD','@value{0,0.00}')]))
    def refresh(values):
        p.x_range.factors=list(values.index)
        scale(p.y_range,values)
        s.data=dict(label=list(values.index),value=list(values),text=[f'${x:,.0f}' for x in values],
                    color=[colors[palette[sorted(df[key].unique()).index(x)%len(palette)]] for x in values.index])
    return p,refresh


category,set_cat=columns('Total Sales per Category','Category',[0,4,1])
region,set_region=columns('Total Profit per Region','Region',[0,5,2,3])


def ring(title,key,h,hole,palette):
    p=chart(title,393,h,x_range=(-1.14,1.14),y_range=(-1.14,1.14),match_aspect=True)
    p.axis.visible=False
    p.title.align='left'
    p.title.text_font_size='12px'
    p.frame_width=148
    p.frame_height=148
    src=ColumnDataSource(dict(label=[],start=[],end=[],value=[],color=[],x=[],y=[],text=[]))
    p.annular_wedge(x=0,y=0,inner_radius=hole,outer_radius=1.09,start_angle='start',end_angle='end',
                    source=src,color='color',line_color='white',legend_field='label')
    p.text('x','y','text',source=src,text_align='center',text_baseline='middle',text_font_size='11px',text_color='#0e304e',background_fill_color='#ffffff',background_fill_alpha=.8)
    p.add_tools(HoverTool(tooltips=[(key,'@label'),('Net profit','$@value{0,0.00}')]))
    legend(p,'right')
    def refresh(values):
        # Negative contributions cannot be represented as signed pie slices.
        total=values.abs().sum()
        signed=(values<0).any()
        p.title.text=title if not signed else 'Absolute profit / loss · '+key
        angle=0
        data={k:[] for k in src.data}
        for label,value in values.items():
            fraction=abs(value)/total if total else 0
            end=angle+2*pi*fraction
            mid=(angle+end)/2
            c=palette[sorted(df[key].unique()).index(label)%len(palette)]
            fields=[label,angle,end,value,colors[c],(.78 if hole else .61)*cos(mid),(.78 if hole else .61)*sin(mid),
                    ('−' if value<0 else '')+f'{fraction:.0%}' if fraction>.045 else '']
            for k,v in zip(data,fields): data[k].append(v)
            angle=end
        src.data=data
    return p,refresh


segment,set_seg=ring('Total Profit by Customer Segment','Segment',201,0,[1,2,6])
def loss_chart(title, key, width):
    p = chart(title, width, 270, y_range=[], x_range=Range1d(-1, 0))
    src = ColumnDataSource(dict(label=[], name=[], value=[], text=[]))
    bars = p.hbar(y='label', left='value', right=0, height=.58,
                  color='#215c99', source=src)
    p.text('value', 'label', 'text', source=src, text_align='right',
           text_baseline='middle', x_offset=-5, text_color=ink, text_font_size='11px')
    p.xaxis.formatter = money()
    tips = [(key, '@name')]
    if key == 'State':
        state_regions = df.groupby('State')['Region'].first().to_dict()
        tips.append(('Region', '@region'))
    tips.append(('Net profit', '@value{$0,0.00}'))
    p.add_tools(HoverTool(renderers=[bars], tooltips=tips))

    def refresh(net):
        worst = net[net < 0].nsmallest(10)
        names = worst.index.get_level_values(-1).tolist()
        labels = [f'{i}. ' + (x[:36]+'…' if len(x)>36 else x) for i,x in enumerate(names,1)]
        p.y_range.factors = labels[::-1]
        p.x_range.start = float(worst.min()) * 1.39 if len(worst) else -1
        p.title.text = title if labels else f'No loss-making {key.lower()}s in selection'
        data = dict(label=labels, name=names, value=list(worst),
                        text=[f'−${abs(x):,.0f}' if abs(x)>=1 else f'−${abs(x):,.2f}' for x in worst])
        if key == 'State':
            data['region'] = [state_regions.get(state) or '—' for state in names]
        src.data = data
    return p, refresh

states, set_states = loss_chart('Top 10 Loss-Making States', 'State', 480)
l, set_products = loss_chart('Top 10 Loss-Making Products', 'Product', 720)


def compact(n):
    if abs(n)>=1e6: return f'{n/1e6:.3f}M'
    if abs(n)>=1000: return f'{n/1000:.1f}K'
    return f'{n:,.0f}'


def update():
    d = df
    for key, values in selection.items():
        if values:
            d = d[d[key].isin(values)]
    sales,profit=d.Sales.sum(),d.Profit.sum()
    metrics=[('Total Sales','$'+compact(sales)),('Total Profit','$'+compact(profit)),
             ('Units Sold',compact(d.Quantity.sum())),('Profit Margin',f'{profit/sales:.2%}' if sales else '—'),
             ('Average Discount',f'{d.Discount.mean():.2%}' if len(d) else '—')]
    cells = ''.join(
        f'<div class="metric"><span>{label}</span><strong>{val}</strong></div>'
        for label, val in metrics
    )
    kpi_html = f'<div class="metrics" title="{d["Order ID"].nunique():,} unique orders">{cells}</div>'
    sums=d.groupby('Year')[['Sales','Profit']].sum()
    a.x_range.factors=list(sums.index)
    annual.data=dict(year=list(sums.index),sales=list(sums.Sales),profit=list(sums.Profit))
    scale(a.y_range,sums.Sales)
    scale(a.extra_y_ranges['profit'],sums.Profit)
    for y,source in trends.items():
        monthly=d[d.Year==y].groupby('Month').Sales.sum()
        source.data=dict(month=months,value=list(monthly.reindex(range(1,13),fill_value=0))) if len(monthly) else dict(month=[],value=[])
    parts={k:[] for k in stack.data}
    b.y_range.factors=sorted(d.Category.unique())
    for cat,group in d.groupby('Category'):
        pos=neg=0
        for sub,v in group.groupby('Sub-Category').Profit.sum().items():
            if v>=0: left,right=pos,pos+v; pos=right
            else: left,right=neg+v,neg; neg=left
            for k,item in zip(parts,[cat,sub,left,right,v,colors[subs.index(sub)%len(colors)]]): parts[k].append(item)
    stack.data=parts
    set_cat(d.groupby('Category').Sales.sum())
    set_region(d.groupby('Region').Profit.sum())
    set_seg(d.groupby('Segment').Profit.sum())
    set_states(d.groupby('State').Profit.sum())
    set_products(d.groupby(['Product ID','Product Name']).Profit.sum())
    st.html(kpi_html)

update()

def show(plot, key):
    plot.sizing_mode = 'stretch_width'
    streamlit_bokeh(plot, use_container_width=True, theme=None, key=key)

left, right = st.columns([43,57])
with left:
    show(a,'annual')
with right:
    show(t,'trend')
with st.container(border=True):
    show(b,'breakdown')
    st.html(f'<div style="display:flex;gap:3px 14px;flex-wrap:wrap;justify-content:center;font:12px Arial;color:#35536d">{key_html}</div>')
for col, plot, key in zip(st.columns(3), [category,region,segment], ['cat','reg','seg']):
    with col:
        show(plot,key)
left, right = st.columns([2,3])
with left:
    show(states,'states')
with right:
    show(l,'products')
