import os, json
from pathlib import Path
from flask import Flask, render_template, request, jsonify, abort, Response

BASE_DIR=Path(__file__).resolve().parent
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024

BRANCHES=[
 {'slug':'hana','name':'Hana Public/School Library','island':'Maui','photo':'hana.png','logo':'hana.png','model':{'type':'meshy','label':'Hana Public/School Library','url':'https://www.meshy.ai/3d-models/Library-with-Palm-Trees-019fe2df-c25a-7696-9b1e-9bb4b2d8a1b5?utm_medium=referral-program&utm_source=meshy&utm_content=Y383N5&share_type=3d-models'}},
 {'slug':'kahului','name':'Kahului Public Library','island':'Maui','photo':'kahului.jpg','logo':'kahului.png','model':None},
 {'slug':'kihei','name':'Kihei Public Library','island':'Maui','photo':'kihei.jpg','logo':'kihei.png','model':None},
 {'slug':'lahaina','name':'Lahaina Public Library','island':'Maui','photo':'lahaina.jpg','logo':'lahaina.png','model':{'type':'sketchfab','label':'Lahaina Public Library','uid':'0e8605eac6d6465a8f6582bde7d99720'}},
 {'slug':'lanai','name':'Lānaʻi Public/School Library','island':'Lānaʻi','photo':'lanai.jpg','logo':'lanai.png','model':None},
 {'slug':'makawao','name':'Makawao Public Library','island':'Maui','photo':'makawao.jpg','logo':'makawao.png','model':None},
 {'slug':'molokai','name':'Molokaʻi Public Library','island':'Molokaʻi','photo':'molokai.jpg','logo':'molokai.png','model':None},
 {'slug':'wailuku','name':'Wailuku Public Library','island':'Maui','photo':'wailuku.jpg','logo':'wailuku.png','model':None},
]
SECTIONS=[
 {'slug':'management','name':'Management','description':'Administration, planning, staff coordination, budgeting, and strategic direction.','items':[
   {'slug':'agenda-calendar','name':'Agenda & Calendar'},
   {'slug':'service-framework-strategic-plan','name':'Service Framework & Strategic Plan'},
   {'slug':'budget-finance','name':'Budget & Finance'},
   {'slug':'staff-information','name':'Staff Information','children':[{'slug':'in-out-sheets','name':'In/Out Sheets'}]},]},
 {'slug':'operations','name':'Operations','description':'Daily branch operations, spaces, procedures, systems, and staff development.','items':[
   {'slug':'building-layout-spaces','name':'Building Layout & Spaces'},
   {'slug':'policies-procedures','name':'Policies & Procedures'},
   {'slug':'training-tutorials','name':'Training & Tutorials'},
   {'slug':'systems-digital-infrastructure','name':'Systems & Digital Infrastructure'},]},
 {'slug':'services','name':'Services','description':'Collections, programming, community engagement, and feedback.','items':[
   {'slug':'collection-development','name':'Collection Development','children':[
      {'slug':'packing-lists-invoices','name':'Packing Lists & Invoices','children':[{'slug':'2025','name':'2025'},{'slug':'2026','name':'2026'}]},
      {'slug':'order-lists','name':'Order Lists','children':[{'slug':'adult-collection','name':'Adult Collection'},{'slug':'young-adult-collection','name':'Young Adult Collection'},{'slug':'juvenile-collection','name':'Juvenile Collection'},{'slug':'audiovisual-collection','name':'Audiovisual Collection'}]},
      {'slug':'licensing-copyright','name':'Licensing & Copyright'}]},
   {'slug':'community-engagement-programming','name':'Community Engagement & Programming'},
   {'slug':'surveys-feedback','name':'Surveys & Feedback'},]},
 {'slug':'communications','name':'Communications','description':'Marketing, branch communications, newsletters, and web updates.','items':[
   {'slug':'marketing','name':'Marketing','children':[{'slug':'newsletters','name':'Newsletters'},{'slug':'flyers-posters','name':'Flyers & Posters'}]},
   {'slug':'website-updates','name':'Website Updates'},]},
]

# Wailuku uses its finalized branch-specific OneDrive information architecture.
# Other branches continue to use the original countywide four-area prototype structure.
WAILUKU_SECTIONS=[
 {'slug':'staff','name':'Staff','description':'Staff information, scheduling, onboarding, training, meetings, performance, and student helper or volunteer support.','items':[
   {'slug':'staff-information','name':'Staff Information','children':[{'slug':'directory-contacts','name':'Directory & Contacts'},{'slug':'roles-responsibilities','name':'Roles & Responsibilities'}]},
   {'slug':'scheduling-coverage','name':'Scheduling & Coverage','children':[{'slug':'staff-schedules','name':'Staff Schedules'},{'slug':'leave-absences','name':'Leave & Absences'},{'slug':'coverage','name':'Coverage'}]},
   {'slug':'onboarding-offboarding','name':'Onboarding & Offboarding'}, {'slug':'training-professional-development','name':'Training & Professional Development'},
   {'slug':'staff-meetings','name':'Staff Meetings','children':[{'slug':'agendas','name':'Agendas'},{'slug':'minutes-notes','name':'Minutes & Notes'}]},
   {'slug':'performance-development','name':'Performance & Development'}, {'slug':'student-helpers-volunteers','name':'Student Helpers & Volunteers'}]},
 {'slug':'patron-services','name':'Patron Services','description':'Circulation, accounts, requests, reference, digital services, public technology, accessibility, and public-space use.','items':[
   {'slug':'circulation','name':'Circulation','children':[{'slug':'checkouts-returns-renewals','name':'Checkout, Return & Renewal'},{'slug':'holds','name':'Holds'},{'slug':'lost-damaged-items','name':'Lost & Damaged Items'},{'slug':'fines-fees','name':'Fines & Fees'}]},
   {'slug':'patron-accounts','name':'Patron Accounts'},{'slug':'requests-interlibrary-services','name':'Requests & Interlibrary Services'},{'slug':'reference-information','name':'Reference & Information'},{'slug':'digital-library-services','name':'Digital Library Services'},{'slug':'public-computers-internet','name':'Public Computers & Internet'},{'slug':'printing-copying-scanning','name':'Printing, Copying & Scanning'},{'slug':'accessibility-services','name':'Accessibility Services'},{'slug':'public-spaces-room-use','name':'Public Spaces & Room Use'}]},
 {'slug':'collections','name':'Collections','description':'Collection development and ordering, receiving and processing, maintenance, inventory, and donations for Wailuku and Bookmobile collections.','items':[
   {'slug':'collection-development-ordering','name':'Collection Development & Ordering','resource_name':'Order Lists','children':[{'slug':'wailuku-orders','name':'Wailuku','children':[{'slug':'adult-orders','name':'Adult'},{'slug':'young-adult-orders','name':'Young Adult'},{'slug':'juvenile-orders','name':'Juvenile'},{'slug':'audiovisual-other-orders','name':'Audiovisual & Other Formats'}]},{'slug':'bookmobile-orders','name':'Bookmobile','children':[{'slug':'bookmobile-adult-orders','name':'Adult'},{'slug':'bookmobile-young-adult-orders','name':'Young Adult'},{'slug':'bookmobile-juvenile-orders','name':'Juvenile'},{'slug':'bookmobile-audiovisual-other-orders','name':'Audiovisual & Other Formats'}]}]},
   {'slug':'receiving-processing','name':'Receiving & Processing','children':[{'slug':'wailuku-receiving','name':'Wailuku'},{'slug':'bookmobile-receiving','name':'Bookmobile'}]},
   {'slug':'collection-maintenance','name':'Collection Maintenance','children':[{'slug':'inventory','name':'Inventory'},{'slug':'weeding-withdrawal','name':'Weeding & Withdrawal'},{'slug':'repair-replacement','name':'Repair & Replacement'},{'slug':'shelf-maintenance','name':'Shelf Maintenance'}]},
   {'slug':'donations','name':'Donations','resource_name':'Donations & Honorbacks'}]},
 {'slug':'programs-outreach','name':'Programs & Outreach','description':'Programs by audience, outreach activity, branch-wide program planning, displays, and exhibits.','items':[
   {'slug':'childrens-programs','name':"Children's Programs"},{'slug':'teen-programs','name':'Teen Programs'},{'slug':'adult-programs','name':'Adult Programs'},{'slug':'family-all-ages-programs','name':'Family & All-Ages Programs'},
   {'slug':'outreach','name':'Outreach','children':[{'slug':'schools','name':'Schools'},{'slug':'community-organizations','name':'Community Organizations'},{'slug':'community-events','name':'Community Events'},{'slug':'outreach-planning','name':'Outreach Planning','resource_name':'Planning Resources'}]},
   {'slug':'program-planning','name':'Program Planning'},{'slug':'displays-exhibits','name':'Displays & Exhibits'}]},
 {'slug':'bookmobile','name':'Bookmobile','description':'Bookmobile-specific service schedules, stops, vehicle records, inspections, maintenance, fuel, and mileage.','items':[
   {'slug':'service-schedule-stops','name':'Service Schedule & Stops'},
   {'slug':'vehicle-operations','name':'Vehicle Operations','children':[{'slug':'vehicle-records','name':'Vehicle Records'},{'slug':'inspections-readiness','name':'Inspections & Readiness','resource_path':['Vehicle Operations','Vehicle Records','Inspections']},{'slug':'maintenance-repairs','name':'Maintenance & Repairs','resource_path':['Vehicle Operations','Vehicle Records','Maintenance & Repairs']},{'slug':'fuel-mileage','name':'Fuel & Mileage','resource_path':['Vehicle Operations','Vehicle Records','Fuel & Mileage']}]}]},
 {'slug':'facilities','name':'Facilities','description':'Building information, maintenance and repairs, janitorial operations, grounds, furniture and equipment, access, and inspections.','items':[
   {'slug':'building-information-spaces','name':'Building Information & Spaces','children':[{'slug':'building-information','name':'Building Information'},{'slug':'floor-plans','name':'Floor Plans','resource_name':'Floor Plans & Layout'},{'slug':'space-information','name':'Space Information'}]},
   {'slug':'maintenance-repairs','name':'Maintenance & Repairs','children':[{'slug':'maintenance-requests','name':'Maintenance Requests'},{'slug':'service-repair-records','name':'Service & Repair Records'}]},
   {'slug':'janitorial','name':'Janitorial','children':[{'slug':'cleaning-schedules','name':'Cleaning Schedules','resource_name':'Cleaning Schedule & Procedures'},{'slug':'cleaning-procedures','name':'Cleaning Procedures','resource_name':'Cleaning Schedule & Procedures'},{'slug':'janitorial-equipment','name':'Janitorial Equipment','resource_name':'Janitorial Equipment & Supplies'}]},
   {'slug':'grounds-exterior','name':'Grounds & Exterior'},{'slug':'furniture-equipment','name':'Furniture & Equipment'},{'slug':'keys-building-access','name':'Keys & Building Access','resource_path':['Building Information & Spaces','Keys & Building Access']},{'slug':'facility-inspections','name':'Facility Inspections'}]},
 {'slug':'technology','name':'Technology','description':'Branch computers and devices, printing equipment, network, phones, audiovisual equipment, systems, inventory, and technical support.','items':[
   {'slug':'computers-devices','name':'Computers & Devices','children':[{'slug':'staff-devices','name':'Staff'},{'slug':'public-devices','name':'Public'}]}, {'slug':'printers-copiers-scanners','name':'Printers, Copiers & Scanners','resource_name':'Printers, Copiers, Scanners'},{'slug':'network-wifi','name':'Network & Wi-Fi','resource_name':'Network & Wifi'},{'slug':'phones','name':'Phones'},{'slug':'audiovisual-equipment','name':'Audiovisual Equipment'},{'slug':'library-systems-software','name':'Library Systems & Software'},{'slug':'technology-inventory','name':'Technology Inventory'},{'slug':'technology-support','name':'Technology Support','resource_name':'Tech Support'}]},
 {'slug':'safety-security','name':'Safety & Security','description':'Emergency preparedness, security procedures, patron behavior, incident reporting, workplace safety, and emergency equipment.','items':[
   {'slug':'emergency-preparedness','name':'Emergency Preparedness','children':[{'slug':'emergency-contacts','name':'Emergency Contacts'},{'slug':'emergency-procedures','name':'Emergency Procedures','children':[{'slug':'evacuation','name':'Evacuation'},{'slug':'disaster-response','name':'Disaster Response'}]}]},
   {'slug':'security-procedures','name':'Security Procedures','resource_path':['Emergency Preparedness','Security Procedures']},
   {'slug':'patron-behavior','name':'Patron Behavior','resource_path':['Emergency Preparedness','Patron Behavior']},
   {'slug':'incident-reports','name':'Incident Reports','resource_path':['Emergency Preparedness','Patron Behavior','Incident Reports']},
   {'slug':'workplace-safety','name':'Workplace Safety','resource_path':['Emergency Preparedness','Workplace Safety']},
   {'slug':'safety-emergency-equipment','name':'Safety & Emergency Equipment','resource_path':['Emergency Preparedness','Workplace Safety','Safety & Emergency Equipment']}]},
 {'slug':'finance-purchasing','name':'Finance & Purchasing','description':'Budget planning, expenditure tracking, purchasing, cash and deposits, and financial reporting.','items':[
   {'slug':'budget','name':'Budget','children':[{'slug':'budget-planning','name':'Budget Planning'},{'slug':'expenditure-tracking','name':'Expenditure Tracking'}]},
   {'slug':'purchasing','name':'Purchasing','children':[{'slug':'supply-lists','name':'Supply Lists','resource_name':'Purchase Orders & Supply Lists'},{'slug':'purchase-requests','name':'Purchase Requests'},{'slug':'purchase-orders','name':'Purchase Orders','resource_name':'Purchase Orders & Supply Lists'},{'slug':'invoices-receipts','name':'Invoices & Receipts','resource_path':['Purchase Orders & Supply Lists','Invoices & Receipts']}]},
   {'slug':'cash-deposits','name':'Cash & Deposits'},{'slug':'financial-reports','name':'Financial Reports','resource_path':['Budget','Budget Planning','Financial Reports']}]},
 {'slug':'branch-management','name':'Branch Management','description':'Daily branch operations, deadlines, goals and planning, statistics, policies, correspondence, records management, assessments, and surveys.','items':[
   {'slug':'daily-branch-operations','name':'Daily Branch Operations','resource_name':'Daily Operations','children':[{'slug':'opening','name':'Opening'},{'slug':'closing','name':'Closing'}]}, {'slug':'branch-calendar-deadlines','name':'Branch Calendar & Deadlines'},
   {'slug':'goals-planning','name':'Goals & Planning','children':[{'slug':'branch-goals','name':'Branch Goals'},{'slug':'strategic-planning','name':'Strategic Planning'},{'slug':'service-planning','name':'Service Planning'}]},
   {'slug':'branch-statistics-reports','name':'Branch Statistics & Reports','children':[{'slug':'monthly-statistics','name':'Monthly Statistics'},{'slug':'annual-statistics','name':'Annual Statistics'},{'slug':'branch-reports','name':'Branch Reports'}]},
   {'slug':'policies','name':'Policies'},{'slug':'official-correspondence','name':'Official Correspondence'},{'slug':'records-management','name':'Records Management'},{'slug':'assessments-surveys','name':'Assessments & Surveys'}]},
 {'slug':'communications','name':'Communications','description':'Newsletters, flyers and posters, website materials, public announcements, media and publicity, branding, photos, and media.','items':[
   {'slug':'newsletters','name':'Newsletters'},{'slug':'flyers-posters','name':'Flyers & Posters'},{'slug':'website','name':'Website'},{'slug':'public-announcements','name':'Public Announcements'},{'slug':'media-publicity','name':'Media & Publicity'},{'slug':'branding-logos','name':'Branding & Logos'},{'slug':'photos-media','name':'Photos & Media','resource_name':'Photos & Videos'}]},
]

QUICK_LINKS=[
 {'label':'HSPLS Website','url':'https://www.librarieshawaii.org/','type':'Public website'},
 {'label':'Branch Directory','url':'https://www.librarieshawaii.org/branch/','type':'Library pages'},
 {'label':'Prototype Guide','url':'/prototype','type':'About this prototype'},
]
SAMPLE_POSTS=[
 {'branch':'Maui County','name':'Workspace Team','time':'Prototype','body':'Welcome to the Staff Board. In a production workspace, branches could share updates, questions, useful resources, and ideas here.'},
 {'branch':'Kihei','name':'Sample Staff Post','time':'Demo','body':'This is an example of a branch sharing a programming idea with colleagues across Maui County.'},
]

def get_branch(slug): return next((b for b in BRANCHES if b['slug']==slug),None)
def get_section(slug, branch_slug=None):
 sections = WAILUKU_SECTIONS if branch_slug == 'wailuku' else SECTIONS
 return next((s for s in sections if s['slug']==slug),None)

def flatten_nodes():
 nodes=[]
 for b in BRANCHES:
  branch_sections = WAILUKU_SECTIONS if b['slug']=='wailuku' else SECTIONS
  nodes.append({'label':b['name'],'url':f"/branch/{b['slug']}",'keywords':f"{b['name']} branch library {b['island']}"})
  for s in branch_sections:
   nodes.append({'label':f"{b['name']} — {s['name']}",'url':f"/branch/{b['slug']}/{s['slug']}",'keywords':f"{b['name']} {s['name']} {s['description']}"})
   def walk(items,trail):
    for item in items:
     label=' › '.join(trail+[item['name']])
     nodes.append({'label':f"{b['name']} — {label}",'url':f"/branch/{b['slug']}/{s['slug']}#{item['slug']}",'keywords':f"{b['name']} {label}"})
     walk(item.get('children',[]),trail+[item['name']])
   walk(s['items'],[s['name']])
 return nodes
SEARCH_INDEX=flatten_nodes()

@app.context_processor
def inject_globals(): return {'branches':BRANCHES,'sections':SECTIONS}
@app.get('/')
def home(): return render_template('home.html',quick_links=QUICK_LINKS,sample_posts=SAMPLE_POSTS)
@app.get('/prototype')
def prototype(): return render_template('prototype.html')
@app.get('/authentication')
def authentication(): return render_template('authentication.html')
@app.get('/branch/<branch_slug>')
def branch(branch_slug):
 b=get_branch(branch_slug)
 if not b: abort(404)
 branch_sections = WAILUKU_SECTIONS if branch_slug == 'wailuku' else SECTIONS
 return render_template('branch.html',branch=b,branch_sections=branch_sections)
@app.get('/branch/<branch_slug>/<section_slug>')
def section(branch_slug,section_slug):
 b,s=get_branch(branch_slug),get_section(section_slug, branch_slug)
 if not b or not s: abort(404)
 if branch_slug == 'wailuku':
  s = dict(s)
  s['visible_items'] = s['items']
 return render_template('section.html',branch=b,section=s)
@app.get('/api/search')
def search():
 q=(request.args.get('q') or '').strip().lower()
 branch=(request.args.get('branch') or '').strip().lower()
 terms=[t for t in q.split() if t]
 scored=[]
 for item in SEARCH_INDEX:
  if branch and f"/branch/{branch}" not in item['url']:
   continue
  hay=(item['label']+' '+item['keywords']).lower()
  if not terms:
   score=1
  else:
   score=sum(4 if t in item['label'].lower() else 1 for t in terms if t in hay)
  if score:
   out=dict(item)
   parts=[p for p in item['url'].split('/') if p]
   out['kind']='branch' if len(parts)==2 else ('section' if len(parts)==3 and '#' not in item['url'] else 'area')
   out['branch_slug']=parts[1] if len(parts)>=2 and parts[0]=='branch' else ''
   scored.append((score,out))
 scored.sort(key=lambda x:(-x[0],x[1]['label']))
 return jsonify([i for _,i in scored[:20]])
# Public viewing only. No remote writes, institutional data, or paid AI calls.
@app.post('/api/feedback')
def feedback():
 return jsonify({'ok':False,'error':'Feedback is browser-local in this public demonstration.'}), 403

@app.post('/api/atlas')
def atlas():
 return jsonify({'ok':False,'error':'Live Atlas is not connected in this public demonstration. Use workspace search to explore the information architecture.'}), 503

@app.get('/api/atlas/health')
def atlas_health():
 return jsonify({'status':'public-demo','live_ai':False})

@app.get('/manifest.webmanifest')
def manifest():
    payload = {
        "name":"Maui County Library Workspace Prototype",
        "short_name":"Maui Workspace",
        "start_url":"/",
        "scope":"/",
        "display":"standalone",
        "background_color":"#f7f4ef",
        "theme_color":"#173f50",
        "description":"Independent public portfolio demonstration of the Maui County Library Workspace.",
        "icons":[{"src":"/static/favicon.svg","sizes":"any","type":"image/svg+xml","purpose":"any maskable"}]
    }
    return Response(json.dumps(payload), mimetype='application/manifest+json')

@app.get('/offline')
def offline():
    return render_template('offline.html')

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', code=404, title='Page not found', message='That workspace location does not exist in this prototype.'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('error.html', code=500, title='Something went wrong', message='The prototype hit an unexpected error. Return to the Staff Hub and try again.'), 500

if __name__=='__main__': app.run(debug=False)
