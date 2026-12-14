"""Simpan bersama Superstore.csv. Jalankan: bokeh serve --show app.py"""
from pathlib import Path
from math import pi, sin, cos
from html import escape
import pandas as pd
from bokeh.io import curdoc
from bokeh.layouts import row, column
from bokeh.models import (Button, CheckboxGroup, ColumnDataSource, Div, HoverTool,
                          LinearAxis, NumeralTickFormatter, Range1d, Span)
from bokeh.plotting import figure

path = Path(__file__).with_name('Superstore.csv')
try:
    df = pd.read_csv(path, encoding='utf-8-sig')
except UnicodeDecodeError:
    df = pd.read_csv(path, encoding='latin1')
df = df.dropna(subset=['Profit','Sales','Order Date']).copy()
dates = pd.to_datetime(df['Order Date'])
df['Year'], df['Month'] = dates.dt.year.astype(str), dates.dt.month
keys = ['Year','Region','Segment','Category']
colors = ['#103764','#3287da','#69bde9','#126d94','#2059a4','#8bcafa','#b5def8',
          '#16487d','#339fc4','#5c80bf','#146eae','#89b3e5','#214983','#479ae4',
          '#0b5479','#4273aa','#83d3ee']
subs = sorted(df['Sub-Category'].unique())
ink = '#233f5c'
card = dict(background='white', border='1px solid #c6d9eb', **{'border-radius':'11px','overflow':'hidden'})
name = 'Superstore Business Performance Overview'
kpis = Div(height=78, margin=0, stylesheets=["""
:host > div, .bk-clearfix {display:block !important;width:100%;min-width:0;}
.metrics {display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;width:100%;}
.metric {box-sizing:border-box;min-width:0;height:78px;display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:4px;padding:6px 3px;text-align:center;
  border:1px solid #c6d9eb;border-radius:11px;background:linear-gradient(180deg,white,#f5faff);color:#425f7b;
  font:600 clamp(11px,1vw,14px)/17px Arial,sans-serif;}
.metric strong {color:#103e71;font:bold clamp(18px,2vw,28px)/1.12 Arial,sans-serif;
  font-variant-numeric:tabular-nums;white-space:nowrap;}
@media(max-width:800px){.metrics{gap:5px}.metric span{display:grid;align-items:center;height:28px;line-height:14px}}
@media(max-width:630px){.metrics{grid-template-columns:repeat(6,minmax(0,1fr))}.metric{grid-column:span 2;height:65px}.metric:nth-child(n+4){grid-column:span 3}}
"""])
filters, sidebar = [], []
filter_css = """
:host {overflow-y:auto; overflow-x:hidden;}
.bk-input-group {gap:0 !important;}
label {display:flex !important;align-items:center;width:100%;height:20px;
flex:none;background:#e9f3fc;color:#204467;padding:0 6px !important;
margin:0 0 2px !important;border-radius:3px;box-sizing:border-box;
font:12px Arial;cursor:pointer;}
label:hover {background:#c9e5fb;}
label:has(input:checked) {background:#135fa7;color:white;}
input {accent-color:#103764;margin-right:6px;}
"""
for key in keys:
    labels = sorted(df[key].dropna().unique().tolist())
    caption = 'Years' if key == 'Year' else key
    title = Div(width=136, height=21, margin=0,
        text=f'<div style="text-align:center;font:bold 13px/21px Arial;color:#153e67">{caption}</div>')
    box = CheckboxGroup(labels=labels, active=[], width=136, height=88,
                        margin=0, stylesheets=[filter_css])
    filters.append(box)
    sidebar.append(column(title, box, width=150, height=115, spacing=0, margin=0,
        styles={'background':'white','border':'1px solid #c6d9eb',
                'border-radius':'8px','padding':'2px 6px','box-sizing':'border-box'}))
clear = Button(label='Reset Filters', width=150, height=30, margin=0,stylesheets=['''
button.bk-btn{background:#124f8d;color:white;border:1px solid #124f8d;border-radius:7px;font-weight:bold}
button.bk-btn:hover{background:#0b3767;color:white}
'''])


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


years=filters[0].labels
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
b=chart('Profit Breakdown by Sub-Category and Category',815,189,y_range=list(filters[3].labels))
b.hbar(y='cat',left='left',right='right',height=.52,source=stack,color='color')
b.xaxis.formatter=money()
b.add_layout(Span(location=0,dimension='height',line_color='#718faa',line_width=1))
b.add_tools(HoverTool(tooltips=[('Category','@cat'),('Sub-category','@sub'),('Profit','$@value{0,0.00}')]))
key_html=''.join(f'<span><b style="color:{colors[i%len(colors)]}">■</b> {escape(v)}</span>' for i,v in enumerate(subs))
key_div=Div(width=225,height=190,margin=0,text=f'<div style="display:grid;grid-template-columns:1fr 1fr;font:11px/18px Arial;color:#35536d;padding:13px 2px">{key_html}</div>')
b.styles={}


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


def update(attr,old,new):
    d=df
    for key,f in zip(keys,filters):
        if f.active: d=d[d[key].isin([f.labels[i] for i in f.active])]
    sales,profit=d.Sales.sum(),d.Profit.sum()
    metrics=[('Total Sales','$'+compact(sales)),('Total Profit','$'+compact(profit)),
             ('Units Sold',compact(d.Quantity.sum())),('Profit Margin',f'{profit/sales:.2%}' if sales else '—'),
             ('Average Discount',f'{d.Discount.mean():.2%}' if len(d) else '—')]
    cells = ''.join(
        f'<div class="metric"><span>{label}</span><strong>{val}</strong></div>'
        for label, val in metrics
    )
    kpis.text = f'<div class="metrics" title="{d["Order ID"].nunique():,} unique orders">{cells}</div>'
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


def reset():
    for f in filters: f.active=[]


for f in filters: f.on_change('active',update)
clear.on_click(reset)
update(None,None,None)

# Each grid cell provides the width for its own Bokeh root.
side=column(*sidebar,clear,spacing=8,margin=0,width=150)
for plot in [a,t,b,category,region,segment,states,l,kpis]:
    plot.width=None
    plot.sizing_mode='stretch_width'
for panel in (segment, states, l):
    panel.styles = {}
breakdown=row(b,key_div,spacing=0,styles=card,sizing_mode='stretch_width',margin=0)
doc=curdoc()
doc.title=name
doc.template_variables["dashboard_title"] = name
for key,model in zip('side stats annual trend parts category region segment states losses'.split(),
                     [side,kpis,a,t,breakdown,category,region,segment,states,l]):
    model.name=key
    doc.add_root(model)
doc.template='''
{% block postamble %}
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
.dashboard-title{display:flex;align-items:center;justify-content:center;
width:100%;min-height:60px;box-sizing:border-box;margin:0;padding:8px 12px;
background:linear-gradient(108deg,#092c56,#125498 58%,#0875a5);border-radius:10px;color:white;text-align:center;font:bold clamp(16px,2vw,26px)/1.2 Arial,sans-serif}
body{margin:0;background:#eff5fb;font-family:Arial;color:#183b5c}
main,.upper,.middle,.bottom{display:grid;gap:10px;grid-template-columns:minmax(0,1fr)}
main{padding:10px;box-sizing:border-box}
section,article{min-width:0}
.upper{grid-template-columns:150px minmax(0,43fr) minmax(0,57fr);grid-template-areas:'side stats stats' 'side annual trend' 'side parts parts'}
.middle{grid-template-columns:repeat(3,minmax(0,1fr))}
.wide{background:white;border:1px solid #c6d9eb;border-radius:11px;overflow:hidden;display:grid;align-items:center}
.bottom{grid-template-columns:minmax(0,2fr) minmax(0,3fr)}
@media(max-width:1060px){.middle,.bottom{grid-template-columns:repeat(2,minmax(0,1fr))}.upper{grid-template-columns:150px minmax(0,1fr);grid-template-areas:'side stats' 'side annual' 'side trend' 'parts parts'}.wide{grid-column:1/-1}}
@media(max-width:630px){.upper{grid-template-columns:minmax(0,1fr);grid-template-areas:'stats' 'side' 'annual' 'trend' 'parts'} .upper>article:first-child{justify-self:center} .upper>article:nth-child(2){min-height:135px}}
</style>
{% endblock %}
{% block contents %}
<main>
<h1 class="dashboard-title">{{ dashboard_title | e }}</h1>
<section class="upper">
<article style="grid-area:side">{{ embed(roots.side) }}</article>
<article style="grid-area:stats">{{ embed(roots.stats) }}</article>
<article style="grid-area:annual">{{ embed(roots.annual) }}</article>
<article style="grid-area:trend">{{ embed(roots.trend) }}</article>
<article style="grid-area:parts">{{ embed(roots.parts) }}</article>
</section>
<section class="middle"><article>{{ embed(roots.category) }}</article><article>{{ embed(roots.region) }}</article><article class="wide">{{ embed(roots.segment) }}</article></section>
<section class="bottom"><article class="wide">{{ embed(roots.states) }}</article><article class="wide">{{ embed(roots.losses) }}</article></section>
</main>
{% endblock %}
'''