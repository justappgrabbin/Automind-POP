from __future__ import annotations
import json
import streamlit as st
from .storage import *
from .registry import load_registry, save_registry, workspace_index
from .orchestrator import handle
from .site_builder import build_public_site

EVIDENCE=['Predicted','Observed','Replicated','Generalized','Established']

def show_computer():
    st.title('✦ Synthia Computer')
    st.caption('Stellar Proximology laboratory command surface')
    st.markdown('''This is the **operating surface for the laboratory**. Stellar Proximology designs and tracks the experiments; Synthia routes local computational work; the other registered systems participate where their capabilities are needed.''')
    if 'stellar_chat' not in st.session_state: st.session_state.stellar_chat=[]
    for msg in st.session_state.stellar_chat[-12:]:
        with st.chat_message(msg['role']): st.markdown(msg['text'])
    prompt=st.chat_input('Talk to the laboratory…')
    if prompt:
        st.session_state.stellar_chat.append({'role':'user','text':prompt})
        result=handle(prompt)
        if result.get('navigate'):
            st.session_state.stellar_nav_request=result['navigate']
        text=result['message']
        if result.get('data'):
            data=result['data']
            if isinstance(data,dict): text += '\n\n```json\n'+json.dumps(data,indent=2)[:7000]+'\n```'
            elif isinstance(data,list): text += '\n\n```json\n'+json.dumps(data[:25],indent=2)[:7000]+'\n```'
        st.session_state.stellar_chat.append({'role':'assistant','text':text}); st.rerun()
    c1,c2,c3,c4=st.columns(4)
    c1.metric('Experiments',len(list_experiments())); c2.metric('Findings',len(list_findings())); c3.metric('Public',len(list_findings(True))); c4.metric('Systems',len(load_registry()))
    with st.expander('Recent laboratory activity',expanded=True):
        for e in recent_events(12): st.write(f"**{e['kind']}** — {e['message']}")

def show_research():
    st.title('🔬 Stellar Research')
    left,right=st.columns([1,1])
    with left:
      st.subheader('Create experiment')
      with st.form('stellar_exp_create'):
        title=st.text_input('Title'); question=st.text_area('Research question'); hypothesis=st.text_area('Hypothesis'); program=st.selectbox('Program',['Stellar Proximology','HumanDesigned Growth','Adaptive Coupling Systems','Proportion of Perspective','Recipient-Aware Communication','Pure Synthia','Pathways to Purpose'])
        if st.form_submit_button('Create experiment') and title.strip(): create_experiment(title.strip(),question,hypothesis,program); st.success('Experiment created'); st.rerun()
    with right:
      st.subheader('Record observation')
      exps=list_experiments(); opts={f"#{e['id']} · {e['title']}":e['id'] for e in exps}
      if opts:
        selected=st.selectbox('Experiment',list(opts)); obs=st.text_area('What was actually observed?')
        if st.button('Record observation',disabled=not obs.strip()): add_observation(opts[selected],obs.strip()); set_status(opts[selected],'observing'); st.success('Observation recorded'); st.rerun()
      else: st.info('Create an experiment first.')
    st.subheader('Experiment registry')
    for e in list_experiments():
      with st.expander(f"{e['title']} · {e['status']} · {e['program']}"):
        st.write('**Question:**',e['question'] or '—'); st.write('**Hypothesis:**',e['hypothesis'] or '—')
        obs=list_observations(e['id']); st.write(f"**Observations:** {len(obs)}")
        for o in obs[:8]: st.write('•',o['observation'])
        status=st.selectbox('Status',['draft','running','observing','analysis','complete','archived'],index=['draft','running','observing','analysis','complete','archived'].index(e['status']) if e['status'] in ['draft','running','observing','analysis','complete','archived'] else 0,key=f"status_{e['id']}")
        if st.button('Update status',key=f"update_{e['id']}"): set_status(e['id'],status); st.rerun()

def show_findings():
    st.title('📑 Findings & Evidence')
    exps=list_experiments(); exp_opts={'No linked experiment':None,**{f"#{e['id']} · {e['title']}":e['id'] for e in exps}}
    with st.form('finding_create'):
      title=st.text_input('Finding title'); summary=st.text_area('Finding / result'); state=st.selectbox('Evidence state',EVIDENCE,index=1); linked=st.selectbox('Experiment',list(exp_opts)); public=st.checkbox('Publish on public Stellar site after review')
      if st.form_submit_button('Save finding') and title.strip() and summary.strip(): add_finding(title.strip(),summary.strip(),state,exp_opts[linked],public); st.success('Finding saved'); st.rerun()
    for f in list_findings():
      with st.container(border=True):
        st.markdown(f"### {f['title']}"); st.caption(f"{f['evidence_state']} · {f.get('experiment_title') or 'Stellar Proximology'}")
        st.write(f['summary']); col1,col2=st.columns([1,3])
        with col1:
          if st.button('Unpublish' if f['public'] else 'Publish',key=f"pub_{f['id']}"): publish_finding(f['id'],not bool(f['public'])); build_public_site(); st.rerun()
        with col2: st.write('🌐 Public' if f['public'] else 'Internal')

def show_systems():
    st.title('🧬 Ecosystem & System Registry')
    reg=load_registry()
    st.caption('This is how the Synthia Computer knows what exists, what each thing is for, and which local actions are available.')
    for name,s in reg.items():
      with st.expander(f"{name} · {s.get('status','unknown')}"):
        st.write(s.get('role','')); st.code(json.dumps(s,indent=2))
    st.subheader('Register another system')
    with st.form('reg_add'):
      name=st.text_input('System name'); role=st.text_area('Role'); kind=st.text_input('Kind',value='project'); status=st.selectbox('Status',['registered','local','external','offline'])
      if st.form_submit_button('Add to registry') and name.strip():
        reg[name.strip()]={'id':name.lower().replace(' ','-'),'role':role,'kind':kind,'status':status,'actions':['status']}; save_registry(reg); st.success('Registered'); st.rerun()

def show_publishing():
    st.title('🌐 Public Site Builder')
    st.write('The supplied Stellar Proximology site is the public research surface. This builder injects reviewed public findings into that site without replacing its existing research/program content.')
    if st.button('Rebuild public Stellar site',type='primary'):
      p=build_public_site(); st.success(f'Built {p}')
    p=build_public_site()
    html=p.read_text(encoding='utf-8')
    st.download_button('Download published Stellar site',html,file_name='stellar-proximology-published.html',mime='text/html')
    st.components.v1.html(html,height=760,scrolling=True)
