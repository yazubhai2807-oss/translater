import html
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
from io import BytesIO
import requests
import streamlit as st
from gtts import gTTS

st.set_page_config(page_title='LingoDesk Pro', page_icon='📚', layout='wide')

COUNTRIES = {
 'Pakistan':('PK','Asia/Karachi'),'India':('IN','Asia/Kolkata'),'UAE':('AE','Asia/Dubai'),
 'Saudi Arabia':('SA','Asia/Riyadh'),'United Kingdom':('GB','Europe/London'),
 'United States':('US','America/New_York'),'Canada':('CA','America/Toronto'),
 'Australia':('AU','Australia/Sydney'),'Turkey':('TR','Europe/Istanbul'),
 'China':('CN','Asia/Shanghai'),'Japan':('JP','Asia/Tokyo'),'South Korea':('KR','Asia/Seoul'),
 'Germany':('DE','Europe/Berlin'),'France':('FR','Europe/Paris'),'Italy':('IT','Europe/Rome'),
 'Spain':('ES','Europe/Madrid'),'Brazil':('BR','America/Sao_Paulo'),
 'South Africa':('ZA','Africa/Johannesburg'),'Singapore':('SG','Asia/Singapore'),
 'Malaysia':('MY','Asia/Kuala_Lumpur'),'Bangladesh':('BD','Asia/Dhaka'),
 'Nepal':('NP','Asia/Kathmandu'),'Qatar':('QA','Asia/Qatar'),
 'Egypt':('EG','Africa/Cairo'),'Nigeria':('NG','Africa/Lagos'),'Kenya':('KE','Africa/Nairobi')}
LANGUAGES = ['Urdu','Arabic','Hindi','Bengali','Sindhi','Punjabi','Pashto','Persian (Farsi)',
 'Chinese (Simplified)','Chinese (Traditional)','Japanese','Korean','French','Spanish','German',
 'Italian','Portuguese','Russian','Turkish','Dutch','Indonesian','Malay','Thai','Vietnamese',
 'Greek','Hebrew','Swahili','English']
TTS = {'Urdu':'ur','Arabic':'ar','Hindi':'hi','Bengali':'bn','Punjabi':'pa','Persian (Farsi)':'fa',
 'Chinese (Simplified)':'zh-CN','Chinese (Traditional)':'zh-TW','Japanese':'ja','Korean':'ko',
 'French':'fr','Spanish':'es','German':'de','Italian':'it','Portuguese':'pt','Russian':'ru',
 'Turkish':'tr','Dutch':'nl','Indonesian':'id','Malay':'ms','Thai':'th','Vietnamese':'vi',
 'Greek':'el','Hebrew':'he','Swahili':'sw','English':'en'}
WMO = {0:'Clear sky',1:'Mainly clear',2:'Partly cloudy',3:'Overcast',45:'Fog',48:'Rime fog',
 51:'Light drizzle',53:'Drizzle',55:'Heavy drizzle',61:'Light rain',63:'Rain',65:'Heavy rain',
 71:'Light snow',73:'Snow',75:'Heavy snow',80:'Rain showers',81:'Rain showers',82:'Heavy showers',
 85:'Snow showers',86:'Heavy snow showers',95:'Thunderstorm',96:'Thunderstorm with hail',99:'Heavy thunderstorm'}

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
.stApp{background:radial-gradient(circle at 8% 5%,#eadfc9 0,transparent 25%),#f6f3ed;color:#263a30;font-family:'DM Sans',sans-serif}
.block-container{max-width:1180px;padding-top:1.5rem}.hero{background:linear-gradient(115deg,#20392f,#456b54);border-radius:24px;padding:30px 36px;color:#fffaf0;margin-bottom:22px;box-shadow:0 15px 40px #20392f22}
.hero h1{font:700 48px 'Playfair Display',serif;color:#fffaf0;margin:5px 0}.hero p{color:#e8eee6;margin:0}
.eyebrow,.section{font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#b88a4c;font-weight:800}.panel{font:700 25px 'Playfair Display',serif;color:#294034;margin:4px 0}
div[data-testid="stTextArea"] textarea,div[data-testid="stTextInput"] input{background:#fffefa;border-radius:12px;border:1px solid #e5dfd4}
.stButton>button,.stDownloadButton>button{background:#b98548;color:white;border:0;border-radius:12px;min-height:44px;font-weight:700}
.metric{background:#fffefa;border:1px solid #e8e1d6;border-radius:15px;padding:14px;min-height:90px}.metric small{color:#78857c;text-transform:uppercase;letter-spacing:1px}.metric strong{display:block;font:700 24px 'Playfair Display',serif;color:#294034;margin-top:5px}.footer{text-align:center;color:#89938a;font-size:12px;margin-top:28px}
</style><div class="hero"><div class="eyebrow">✦ Language · Voice · World</div><h1>📚 LingoDesk Pro</h1><p>Your language workspace: professional translation, voice tools, country calendars and weather.</p></div>''', unsafe_allow_html=True)

with st.expander('🔐 Your personal Groq API settings', expanded=True):
 c1,c2=st.columns([1.2,1])
 api_key=c1.text_input('Your Groq API key',type='password',placeholder='Paste your own key')
 model=c2.text_input('Translation model ID',value='openai/gpt-oss-120b')
 st.caption('Each visitor enters their own key. The app does not save it.')

tab1,tab2,tab3=st.tabs(['✍️ Translator Studio','🌍 Calendar & Weather','ℹ️ Help'])
with tab1:
 a,b=st.columns(2,gap='large')
 with a:
  st.markdown('<div class="section">01 — Your text</div><div class="panel">Write or speak</div>',unsafe_allow_html=True)
  voice=st.audio_input('🎙️ Record a voice message')
  if voice and st.button('Convert voice to text'):
   if not api_key.strip(): st.warning('Enter your Groq API key above.')
   elif len(voice.getvalue())>25*1024*1024: st.error('Audio exceeds Groq free-tier 25 MB file limit.')
   else:
    try:
     with st.spinner('Transcribing voice...'):
      rr=requests.post('https://api.groq.com/openai/v1/audio/transcriptions',headers={'Authorization':f'Bearer {api_key.strip()}'},files={'file':(getattr(voice,'name','voice.webm'),voice.getvalue(),getattr(voice,'type','audio/webm') or 'audio/webm')},data={'model':'whisper-large-v3-turbo','response_format':'json'},timeout=120)
     if rr.ok: st.session_state['voice_text']=rr.json().get('text',''); st.success('Voice converted. Edit the text if needed.')
     else: st.error(f'Transcription error {rr.status_code}: {rr.text[:500]}')
    except requests.RequestException as e: st.error(f'Network error: {e}')
  source=st.text_area('English text',value=st.session_state.get('voice_text',''),height=230,placeholder='Type English text here, or record your voice...')
  st.caption(f'{len(source)} characters · {len(source.split())} words')
 with b:
  st.markdown('<div class="section">02 — Translation settings</div><div class="panel">Choose your result</div>',unsafe_allow_html=True)
  target=st.selectbox('Translate into',LANGUAGES,index=0)
  tone=st.selectbox('Writing style',['Natural','Formal / Professional','Friendly / Casual','Academic','Business'])
  audience=st.selectbox('Audience',['General','Students','Work / Business','Customers','Friends & Family'])
  context=st.text_input('Context (optional)',placeholder='e.g. school email, business message')
  glossary=st.text_input('Preferred terms (optional)',placeholder='e.g. AI = Artificial Intelligence')
  preserve=st.checkbox('Preserve paragraphs and formatting',True)
  go=st.button('✦ Translate text',type='primary',use_container_width=True)
 if go:
  if not api_key.strip(): st.warning('Enter your Groq API key.')
  elif not source.strip(): st.warning('Enter text or record your voice first.')
  elif not model.strip(): st.warning('Enter a model ID.')
  else:
   prompt=(f'You are an expert professional translator. Translate from English into {target}. Style: {tone}. Audience: {audience}. Preserve meaning, nuance, names and numbers. '+('Preserve paragraphs and formatting. ' if preserve else 'Use clean readable formatting. ')+'Do not summarize, omit content, or add facts. Return only the translation.')
   if context.strip(): prompt+=f' Context: {context.strip()}.'
   if glossary.strip(): prompt+=f' Preferred terminology: {glossary.strip()}.'
   try:
    with st.spinner(f'Translating into {target}...'):
     r=requests.post('https://api.groq.com/openai/v1/chat/completions',headers={'Authorization':f'Bearer {api_key.strip()}','Content-Type':'application/json'},json={'model':model.strip(),'messages':[{'role':'system','content':prompt},{'role':'user','content':source.strip()}],'temperature':0.2},timeout=120)
    if r.ok: st.session_state['translation']=r.json()['choices'][0]['message']['content'].strip(); st.session_state['target_language']=target
    else:
     try: err=r.json().get('error',{}); msg=err.get('message',r.text); code=err.get('code','')
     except ValueError: msg=r.text; code=''
     if r.status_code==401: st.error('API key rejected. Check your key.')
     elif r.status_code==404 or code=='model_not_found': st.error('Model unavailable. Check its ID in Groq Console.')
     elif r.status_code==429: st.error('Rate limit reached. Wait and try again.')
     else: st.error(f'Groq API error ({r.status_code}): {msg}')
   except requests.RequestException as e: st.error(f'Network error: {e}')
   except (KeyError,IndexError,TypeError,ValueError): st.error('Unexpected API response.')
 if st.session_state.get('translation'):
  result=st.session_state['translation']; lang=st.session_state.get('target_language','Urdu')
  st.markdown('---')
  st.markdown(f'<div class="section">03 — Completed translation</div><div class="panel">Your text in {html.escape(lang)}</div>',unsafe_allow_html=True)
  st.text_area('Translation result',value=result,height=220)
  dcol,vcol=st.columns(2)
  dcol.download_button('⬇ Download translation',result.encode('utf-8'),file_name=f'translation_{lang.lower().replace(" ","_")}.txt',mime='text/plain',use_container_width=True)
  if vcol.button('🔊 Prepare spoken translation',use_container_width=True):
   code=TTS.get(lang)
   if not code: st.warning('Text-to-speech is not configured for this language.')
   else:
    try:
     with st.spinner('Creating speech audio...'):
      buff=BytesIO(); gTTS(text=result,lang=code,slow=False).write_to_fp(buff); st.session_state['speech_audio']=buff.getvalue()
    except Exception as e: st.error(f'Speech service error: {e}')
  if st.session_state.get('speech_audio'): st.audio(st.session_state['speech_audio'],format='audio/mp3')

with tab2:
 st.markdown('<div class="section">World desk</div><div class="panel">Country calendar & weather</div>',unsafe_allow_html=True)
 c1,c2=st.columns(2); country=c1.selectbox('Choose country',list(COUNTRIES.keys())); city=c2.text_input('City',value='Karachi' if country=='Pakistan' else '',placeholder='e.g. London, Dubai, Tokyo')
 country_code,tz_name=COUNTRIES[country]; local=datetime.now(ZoneInfo(tz_name)); today=local.date(); yesterday=today-timedelta(days=1)
 m1,m2,m3=st.columns(3)
 for col,label,value,sub in [(m1,'Local date',today.strftime('%d %b %Y'),today.strftime('%A')),(m2,'Local time',local.strftime('%I:%M %p'),tz_name),(m3,'Yesterday',yesterday.strftime('%d %b %Y'),yesterday.strftime('%A'))]:
  col.markdown(f'<div class="metric"><small>{label}</small><strong>{value}</strong><span>{sub}</span></div>',unsafe_allow_html=True)
 st.markdown('#### 📅 Calendar'); chosen=st.date_input('Select a date',value=today); st.info(f'{chosen.strftime("%A, %d %B %Y")} · {country}')
 st.markdown("#### 🌦️ Today's and yesterday's weather")
 if st.button('Get weather information',type='primary',use_container_width=True):
  if len(city.strip())<2: st.warning('Enter a city name.')
  else:
   try:
    with st.spinner('Finding city and weather...'):
     geo=requests.get('https://geocoding-api.open-meteo.com/v1/search',params={'name':city.strip(),'count':8,'language':'en','countryCode':country_code},timeout=20); geo.raise_for_status(); places=geo.json().get('results',[])
     if not places: st.warning('City not found in this country. Check spelling.')
     else:
      place=places[0]; weather=requests.get('https://api.open-meteo.com/v1/forecast',params={'latitude':place['latitude'],'longitude':place['longitude'],'timezone':tz_name,'past_days':1,'forecast_days':1,'current':'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m','daily':'weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum'},timeout=30); weather.raise_for_status(); st.session_state['weather_result']=(place,weather.json(),country)
   except requests.RequestException as e: st.error(f'Weather service error: {e}')
   except (KeyError,ValueError,TypeError): st.error('Could not process weather data.')
 saved=st.session_state.get('weather_result')
 if saved and saved[2]==country:
  place,wd,_=saved; st.markdown(f"### 📍 {place['name']}, {place.get('country',country)}"); cur=wd.get('current',{})
  if cur:
   cols=st.columns(4); metrics=[('Temperature',f"{cur.get('temperature_2m','—')} °C"),('Feels like',f"{cur.get('apparent_temperature','—')} °C"),('Humidity',f"{cur.get('relative_humidity_2m','—')}%"),('Wind',f"{cur.get('wind_speed_10m','—')} km/h")]
   for col,(label,value) in zip(cols,metrics): col.markdown(f'<div class="metric"><small>{label}</small><strong>{value}</strong></div>',unsafe_allow_html=True)
   st.caption(f"Current conditions: {WMO.get(int(cur.get('weather_code',-1)),'Weather conditions')} · Precipitation: {cur.get('precipitation','—')} mm")
  daily=wd.get('daily',{}); dates=daily.get('time',[]); cols=st.columns(max(1,len(dates)))
  for i,day in enumerate(dates):
   dt=date.fromisoformat(day); label='Yesterday' if dt==yesterday else 'Today' if dt==today else dt.strftime('%d %b'); code=int(daily.get('weather_code',[-1]*len(dates))[i]); high=daily.get('temperature_2m_max',['—']*len(dates))[i]; low=daily.get('temperature_2m_min',['—']*len(dates))[i]; rain=daily.get('precipitation_sum',['—']*len(dates))[i]
   cols[i].markdown(f'<div class="metric"><small>{label} · {dt:%d %b}</small><strong>{high}° / {low}°</strong><span>{WMO.get(code,"Weather conditions")}</span><br><small>Precipitation: {rain} mm</small></div>',unsafe_allow_html=True)
  st.caption("Weather by Open-Meteo. Current conditions are model-based; yesterday's values are historical/reanalysis estimates.")

with tab3:
 st.markdown('<div class="panel">How to use LingoDesk Pro</div>',unsafe_allow_html=True)
 st.markdown('''**Translator Studio**\n1. Enter your own Groq API key.\n2. Type English text or record a voice message and transcribe it.\n3. Choose target language, style and audience.\n4. Add context or preferred terminology.\n5. Download the translation or listen to it.\n\n**Calendar & Weather**\n1. Select a country and enter a city.\n2. View its local date, time and timezone.\n3. Select a calendar date.\n4. Fetch current weather and compare today with yesterday.\n\n**Service notes**\n- Groq usage limits depend on your account.\n- Weather and city lookup use Open-Meteo and need no separate weather API key.\n- Voice input uses Groq Whisper; spoken output uses gTTS and needs internet access.''')
st.markdown('<div class="footer">LINGODESK PRO · Words without borders ✦<br>Groq · Open-Meteo · gTTS</div>',unsafe_allow_html=True)
