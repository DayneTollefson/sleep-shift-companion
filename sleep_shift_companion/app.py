"""Sleep & Shift Companion — educational Streamlit prototype for healthcare workers."""
from __future__ import annotations

from datetime import date, datetime, timedelta, time
import statistics

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import (SOURCES, init_db, fetch_logs, save_log, delete_log,
                  clear_logs, export_csv, recommendations, demo_rows)

st.set_page_config(page_title='Sleep & Shift | Companion', page_icon='🌙', layout='wide', initial_sidebar_state='expanded')
init_db()

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:radial-gradient(circle at 84% 4%,rgba(94,84,164,.15),transparent 29%),#0d111e;color:#e8eaf5;}
[data-testid="stSidebar"] {background:#121728;border-right:1px solid #292d42;}
h1,h2,h3 {font-family:'Outfit',sans-serif !important;letter-spacing:-.03em;}
h1{font-size:2.35rem!important;font-weight:700!important;color:#f4f1ff!important;}
h2{color:#f4f1ff!important;}
p,li{color:#b9bdd0;}
[data-testid="stMetric"] {background:#171d31;border:1px solid #292f46;border-radius:20px;padding:21px;min-height:120px;}
[data-testid="stMetricLabel"] {color:#a5a9c2;}
[data-testid="stMetricValue"] {color:#f5f1ff;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#33354a!important;border-radius:20px!important;}
.stButton>button[kind="primary"], [data-testid="stFormSubmitButton"] button {background:#b2a7ed!important;border:none!important;color:#14162a!important;border-radius:12px!important;font-weight:700!important;}
.stButton>button {border-radius:12px!important;}
[data-testid="stAlert"] {border-radius:15px;}
.stTextInput input, .stTextArea textarea {border-radius:12px;}
.hero {border:1px solid #35364e;border-radius:25px;background:linear-gradient(113deg,#202744,#242144 62%,#3b3268);padding:27px 32px;margin:12px 0 22px;}
.hero .kicker {font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:#d1c8ff;font-weight:700;}
.hero h2 {font-size:36px;margin:13px 0 6px;color:#fbfaff;}
.hero p {max-width:700px;color:#cfd2e1;margin:0;}
.tag {color:#bdb3ff;font-size:12px;letter-spacing:.16em;text-transform:uppercase;font-weight:700;}
.small {font-size:13px;color:#999db7;}
.sourcepill {font-size:12px;color:#c6baff;border:1px solid #6b648f;padding:4px 10px;border-radius:20px;}
a {color:#c1b3ff!important;}
</style>''', unsafe_allow_html=True)

with st.sidebar:
    st.markdown('## 🌙 Sleep & Shift')
    st.caption('A sleep companion for healthcare workers')
    section = st.radio('Explore', ['Overview','Log sleep','Your trends','Sleep tips','Your data'], label_visibility='collapsed')
    st.divider()
    st.caption('Designed for a student I/O psychology training project. No wearable or hospital system is connected.')
    st.caption('🔒 Local, single-user prototype. Do not enter patient details or use on a shared public server.')

rows = fetch_logs()
df = pd.DataFrame(rows)


def heading(kicker, title, description):
    st.markdown(f'<div class="tag">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.write(description)


def display_recs(logs, count=3):
    suggestions = recommendations(logs)[:count]
    cols = st.columns(min(len(suggestions), 2), gap='medium')
    for i, rec in enumerate(suggestions):
        with cols[i % len(cols)]:
            with st.container(border=True):
                st.markdown(f'**{rec["title"]}**')
                st.write(rec['body'])
                st.markdown(f'↗ [Read more: {rec["source"]}]({SOURCES[rec["source"]]})')


def chart_plot(logs):
    subset = sorted(logs[:14], key=lambda r:r['sleep_end'])
    dates = [datetime.fromisoformat(r['sleep_end']).strftime('%b %d') for r in subset]
    vals = [r['duration_hrs'] for r in subset]
    colors = ['#bcb0fa' if v >= 7 else '#68779e' for v in vals]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=dates, y=vals, marker_color=colors, marker_line_width=0, hovertemplate='%{x}: %{y:.1f} hours<extra></extra>'))
    fig.add_hline(y=7, line_dash='dash', line_color='#b6afd6', opacity=.7, annotation_text='7 hours', annotation_font_color='#b6afd6')
    fig.update_layout(height=320, margin=dict(l=4,r=12,t=16,b=4),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font_color='#aeb2ca',showlegend=False,yaxis=dict(range=[0,max(10,max(vals)+1)],gridcolor='#30364c',title='Hours'),xaxis=dict(showgrid=False,title=None))
    st.plotly_chart(fig, use_container_width=True, theme=None)

if section == 'Overview':
    st.markdown('''<div class="hero"><div class="kicker">YOUR SLEEP, YOUR SCHEDULE</div><h2>Make room for rest. ☾</h2><p>Track your sleep around long and changing shifts. Find patterns, learn what helps, and make a plan that works with your life—not just a perfect schedule.</p></div>''', unsafe_allow_html=True)
    if rows:
        recent = rows[:7]
        avg = statistics.mean(r['duration_hrs'] for r in recent)
        cols = st.columns(3)
        cols[0].metric('Avg. sleep · last 7 entries', f'{avg:.1f} hrs')
        cols[1].metric('Most recent sleep', f'{recent[0]["duration_hrs"]:.1f} hrs')
        cols[2].metric('Recent fatigue · 1–5', f'{statistics.mean(r["fatigue"] for r in recent):.1f} / 5')
        st.markdown('### Your recent sleep')
        chart_plot(rows)
        st.markdown('### Ideas based on your logs')
        display_recs(rows)
    else:
        a,b = st.columns([1.3,1])
        with a:
            st.markdown('### Your dashboard starts here')
            st.write('Add your first sleep entry. You can track how long you slept, what kind of shift you worked, how rested you felt, and whether you had the chance to take a break.')
            if st.button('Start logging →',type='primary'):
                st.session_state['go_log'] = True
                st.rerun()
        with b:
            with st.container(border=True):
                st.markdown('**What you will see**')
                st.write('🌙 Sleep hours over time')
                st.write('📈 Restfulness and fatigue patterns')
                st.write('💜 Tips that fit your logs')
        if st.session_state.get('go_log'):
            st.info('Choose **Log sleep** in the left menu to add your first entry.')
    st.caption('Self-reported information only. This is not a medical test, fitness-for-duty assessment, or patient safety clearance.')

elif section == 'Log sleep':
    heading('DAILY CHECK-IN','Log your sleep','A short check-in after waking up. Daytime and overnight sleep are both supported.')
    with st.form('sleep_entry',clear_on_submit=False):
        st.markdown('#### When did you sleep?')
        left,right = st.columns(2)
        with left:
            start_date=st.date_input('Date you went to sleep',value=date.today()-timedelta(days=1))
            start_time=st.time_input('Time you went to sleep',value=time(23,0),step=900)
        with right:
            end_date=st.date_input('Date you woke up',value=date.today())
            end_time=st.time_input('Time you woke up',value=time(6,30),step=900)
        start=datetime.combine(start_date,start_time)
        end=datetime.combine(end_date,end_time)
        duration=(end-start).total_seconds()/3600
        if 0.25 <= duration <= 20:
            st.caption(f'Estimated sleep from entered times: **{duration:.1f} hours**. If you were awake for a long time in bed, adjust your sleep start/end times to reflect actual sleep as closely as possible.')
        st.divider()
        st.markdown('#### How did you feel?')
        left,right = st.columns(2)
        with left:
            rest=st.slider('How rested did you feel when you woke up?',1,5,3,help='1 = not rested at all, 5 = very rested')
            shift=st.selectbox('Shift around this sleep period', ['Day shift','Night shift','Rotating shift','Off day'])
        with right:
            fatigue=st.slider('How tired did you feel during your most recent shift/day?',1,5,3,help='1 = not tired, 5 = extremely tired')
            got_break=st.selectbox('Were you able to take a planned break?', ['Not applicable','Yes','No'])
        st.markdown('#### A few sleep habits')
        late=st.checkbox('I had caffeine within about 6 hours before sleep')
        dark=st.checkbox('My sleep space was dark',value=True)
        quiet=st.checkbox('My sleep space was quiet',value=True)
        note=st.text_area('Optional note (no patient information)',placeholder='Example: Worked overnight, room was warm, woke up a few times…',height=85)
        submitted=st.form_submit_button('Save sleep entry',type='primary',use_container_width=True)
        if submitted:
            try:
                save_log(dict(start=start,end=end,restfulness=rest,fatigue=fatigue,shift_type=shift,got_break=got_break,late_caffeine=late,dark_room=dark,quiet_room=quiet,note=note))
                st.success('Saved! Your new entry is on the dashboard.')
            except ValueError as exc:
                st.error(str(exc))

elif section == 'Your trends':
    heading('UNDERSTAND YOUR PATTERNS','Your sleep trends','See what you have recorded without turning every night into a grade.')
    if not rows:
        st.info('Add a sleep entry first to see trends.')
    else:
        recent=rows[:14]
        avg=statistics.mean(r['duration_hrs'] for r in recent)
        a,b,c=st.columns(3)
        a.metric('Average sleep',f'{avg:.1f} hours')
        b.metric('Average restfulness',f'{statistics.mean(r["restfulness"] for r in recent):.1f} / 5')
        c.metric('Entries logged',str(len(rows)))
        st.markdown('### Sleep duration')
        chart_plot(rows)
        chart_df=pd.DataFrame(recent)
        chart_df['Wake date']=pd.to_datetime(chart_df['sleep_end']).dt.strftime('%b %d')
        chart_df=chart_df.iloc[::-1]
        st.markdown('### How rested and tired you felt')
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=chart_df['Wake date'], y=chart_df['restfulness'],name='Rested after waking',mode='lines+markers',line=dict(color='#bcb0fa',width=3)))
        fig.add_trace(go.Scatter(x=chart_df['Wake date'], y=chart_df['fatigue'],name='Fatigue during shift/day',mode='lines+markers',line=dict(color='#78a2d8',width=3)))
        fig.update_layout(height=300,margin=dict(l=0,r=10,t=15,b=0),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font_color='#b9bdd0',yaxis=dict(range=[1,5],dtick=1,gridcolor='#30364c'),xaxis=dict(showgrid=False),legend=dict(orientation='h',y=1.2))
        st.plotly_chart(fig,use_container_width=True,theme=None)
        st.caption('These charts describe what you entered. They do not measure sleep stages, identify sleep disorders, or determine whether you can safely work.')

elif section == 'Sleep tips':
    heading('SMALL STEPS','Tips for better sleep','These tips come from your research sources. Suggestions based on your logs are not diagnoses.')
    st.markdown('### Based on your recent entries')
    display_recs(rows,5)
    st.divider()
    st.markdown('### Tips worth trying')
    basics=[
        ('🌗','Make your room dark and quiet','Use blackout curtains, an eye mask, earplugs, or white noise. This can be especially useful when sleeping after a night shift.','National Sleep Foundation'),
        ('☕','Pay attention to caffeine','Caffeine can affect you for hours. Try to avoid it near your planned sleep time.','Mayo Clinic'),
        ('📅','Keep a routine when you can','Consistent sleep and wake times can help. Rotating shifts may make this difficult, so focus on what is realistic.','Mayo Clinic'),
        ('🛁','Wind down before sleep','Try reading, relaxing music, or a calm bedtime routine.','National Sleep Foundation'),
        ('🏥','Your workplace matters too','Long shifts and short recovery time can make good sleep difficult. Consider talking with supervisors about breaks and schedule patterns.','Caruso (2014)'),
        ('⚠️','Take fatigue concerns seriously','If you feel too tired for a safety-sensitive task, follow your workplace policies and ask for support.','Healthcare fatigue audit (2025)')
    ]
    for i in range(0,len(basics),2):
        cols=st.columns(2,gap='medium')
        for col, tip in zip(cols,basics[i:i+2]):
            with col:
                with st.container(border=True):
                    st.markdown(f'### {tip[0]} {tip[1]}')
                    st.write(tip[2])
                    st.markdown(f'[Source: {tip[3]}]({SOURCES[tip[3]]})')
    st.info('If sleep difficulties are ongoing, consider speaking with a healthcare professional. This tool does not provide medical treatment or replace workplace safety procedures.')

elif section == 'Your data':
    heading('YOU ARE IN CONTROL','Your saved entries','This prototype stores entries in a SQLite file on the computer running the app. There is no login or cloud sync.')
    st.warning('Single-user classroom prototype: do not deploy publicly with real employee records. A real hospital version would need authentication, encryption, access controls, retention policies, and privacy review.')
    if not rows:
        st.info('No records saved yet.')
    else:
        st.download_button('⬇ Download my sleep logs (CSV)', data=export_csv(rows),file_name='my_sleep_logs.csv',mime='text/csv')
        shown=df.copy()
        shown['Wake-up']=pd.to_datetime(shown['sleep_end']).dt.strftime('%b %d, %Y • %I:%M %p')
        shown=shown.rename(columns={'duration_hrs':'Hours','shift_type':'Shift','restfulness':'Rested (1–5)','fatigue':'Fatigue (1–5)'})
        st.dataframe(shown[['id','Wake-up','Hours','Shift','Rested (1–5)','Fatigue (1–5)']],hide_index=True,use_container_width=True)
        labels={str(r['id']):f'#{r["id"]} — {datetime.fromisoformat(r["sleep_end"]).strftime("%b %d, %Y")}' for r in rows}
        selected=st.selectbox('Choose an entry to delete',list(labels.keys()),format_func=lambda x:labels[x])
        if st.button('Delete selected entry'):
            delete_log(int(selected)); st.rerun()
        with st.expander('Delete all my entries'):
            confirm=st.checkbox('I understand this permanently deletes every saved entry')
            if st.button('Delete all entries',disabled=not confirm):
                clear_logs();st.rerun()
    st.divider()
    with st.expander('Load fictional class-demo entries'):
        st.write('Adds 10 clearly fictional entries so you can demo charts without collecting data from real employees.')
        if st.button('Add sample data'):
            for p in demo_rows(): save_log(p)
            st.success('Fictional demo entries added.');st.rerun()
    st.markdown('### Research sources')
    for name,url in SOURCES.items():
        st.markdown(f'- [{name}]({url})')
    st.caption('The CDC Stacks link in the report is another copy of the Caruso (2014) paper. The Harvard page could not be inspected and is not used to generate these tips.')

