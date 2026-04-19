from flask import Flask,render_template,redirect,request,session,flash,url_for,g
import datetime
import sys
import random
import time

import json

import DcAccessMgmt_db
import ConAccessMgmt_db
import ASC_AccessMgmt_db
import Ret_AccessMgmt_db
import sensitive_Info_db
import Super_userAccessMgmt_db


import sendSms
from passlib.hash import sha256_crypt
from functools import wraps

import dc_accessInfo
import contractor_accessInfo
import ASC_accessInfo
import retailer_accessInfo

from configparser import ConfigParser
import configparser

config = configparser.ConfigParser()
config.read('config.ini')


app = Flask(__name__)
app.config.update(SESSION_COOKIE_NAME = 'session_access')

app.secret_key=config['SecretKey']['SECRET_KEY']


edit_record=False 
rPerPage = config['page_count']['RECORDS_PER_PAGE']
defaultPage = config['page_count']['DEFAULT_PAGE']
searchAll = config['search_dccode']['SEARCH_ALL']

searchDC_num = config['search_dccode']['SEARCH_DC_NUM']
searchDC_name = config['search_dccode']['SEARCH_DC_NAME']

searchCON_num = config['search_concode']['SEARCH_CON_NUM']
searchCON_name = config['search_concode']['SEARCH_CON_NAME']

searchRET_num = config['search_retcode']['SEARCH_RET_NUM']
searchRET_name = config['search_retcode']['SEARCH_RET_NAME']

searchASC_num = config['search_asccode']['SEARCH_ASC_NUM']
searchASC_name = config['search_asccode']['SEARCH_ASC_NAME']


# -------------------------------------------------------------------------------------------------
# Login required
def login_required(f):
  @wraps(f)
  def wrap(*args, **kwargs):
    if 'username_access' in session:
      return f(*args, **kwargs)
    else:
      print('you need to login first')
      return redirect(url_for('login'))
  return wrap

@app.route("/")
@login_required
def index():
  dc_cursor = DcAccessMgmt_db.get_dc_details_paginated(0, 30)
  dc_count = int(dc_cursor[2])
  con_cursor = ConAccessMgmt_db.get_con_details_paginated(0, 30)
  con_count = int(con_cursor[2])
  asc_cursor = ASC_AccessMgmt_db.get_asc_details_paginated(0, 30)
  asc_count = int(asc_cursor[2])
  ret_cursor = Ret_AccessMgmt_db.get_ret_details_paginated(0, 30)
  ret_count = int(ret_cursor[2])
  return render_template('home.html', user = session['username_access'],
                                      count_dcuser = dc_count, 
                                      count_conuser = con_count,
                                      count_ascuser = asc_count,
                                      count_retuser = ret_count,
                                      )
def generate_password(letters_count, digits_count):
  sample_str = ''.join((random.choice(string.ascii_letters) for i in range(letters_count)))
  sample_str += ''.join((random.choice(string.digits) for i in range(digits_count)))
  sample_list = list(sample_str)
  final_string = ''.join(sample_list)
  return final_string

def sha_encryption(un_encrypted_password):
  encrypted_password = sha256_crypt.encrypt(un_encrypted_password)
  return encrypted_password
# Forget Password for Superusers

@app.route('/reset_password', methods=['POST'])
def reset_password():
  checkForMail = []
  check=[]
  incorrect_credentials_flag = False
  email = request.form['email']
  phone = request.form['phone']
  check_for_pw = Super_userAccessMgmt_db.check_password(email)
  for c in check_for_pw:
    checkForMail.append(c)
  if checkForMail :
    if checkForMail[0]['user_contact'] == phone:
      newPass = generate_password(4, 2)
      newPass_en = sha_encryption(newPass)
      for check in checkForMail:
        check['password'] = newPass_en
        Super_userAccessMgmt_db.update_one_password(email, check)
        send_sms_user(newPass, phone)
        flash('Successfully reset the password')
    else:
      print('incorrect Contact Number')
      incorrect_credentials_flag = True
      flash('incorrect user credentials')
  else:
    print("Incorrect credentials")
    incorrect_credentials_flag = True
    flash('incorrect user credentials')
  return redirect(url_for('login'))

# -------------------------------------------------------------------------------------------------------------
search_activated_dc = False
dc_records = []
searched_dc_page_no = ''
searched_dc_page_term = ''
totalPages = 0
recordsPerPage = 0
count_dcUser = 0
dc_num = 0
dc_name = ''

# Door Center Section
@app.route("/DC")
@login_required
def dcWrapper():
  global defaultPage
  global rPerPage
  global search_activated_dc
  global dc_records
  global searched_dc_page_no
  global searched_dc_page_term
  global totalPages
  global recordsPerPage
  global count_dcUser

  dc_info = []
  dcInfo_list = []
  dc_list = []
  search_page_code = ''
  search_page_term = ''

  
  if search_activated_dc:
    dcInfo_list = dc_records
    search_page_code = searched_dc_page_no
    search_page_term = searched_dc_page_term
  else:
    dc_cursor = DcAccessMgmt_db.get_dc_details_paginated(int(defaultPage),int(rPerPage))
    
    recordsPerPage = int(dc_cursor[1])
    count_dcUser = int(dc_cursor[2])
    totalPages = int(dc_cursor[3])
    search_page_code = '0'
    search_page_term = 'all'

    for u in dc_cursor[0]:
      dcInfo_list.append(u)

  dc_rec = DcAccessMgmt_db.get_dc_details_from_dc_db()
  for dc in dc_rec:
    dc_list.append(dc)
  search_activated_dc = False
  return render_template('DCform.html', 
                          dclist = dcInfo_list, 
                          dc_info_list = dc_list, 
                          user = session['username_access'], 
                          totalPages = totalPages, 
                          records_pages = recordsPerPage, 
                          count_user = count_dcUser,
                          search_code = search_page_code,
                          search_term = search_page_term )

@app.route("/DC_page/<pagenum>/<records_pages>/<search_code>/<search_term>", methods = ['POST'])
@login_required
def dcWrapper_paginated(pagenum,records_pages,search_code,search_term):
  global defaultPage
  global rPerPage
  global search_activated_dc
  global dc_records
  global searched_dc_page_no
  global searched_dc_page_term

  global totalPages
  global recordsPerPage
  global count_dcUser

  dc_info = []
  dcInfo_list = []
  dc_list = []
  search_page_code = ''
  search_page_term = ''
  
  if search_code == '0':
    dc_cursor = DcAccessMgmt_db.get_dc_details_paginated(int(pagenum),int(records_pages))
    dc_info = dc_records
    searched_dc_page_no = '0'
    searched_dc_page_term = 'all'
    search_activated_dc = False

  elif search_code == '1':
    dc_cursor = DcAccessMgmt_db.search_by_id(search_term,int(pagenum),int(records_pages))
    dc_records = dc_cursor
    searched_dc_page_no = '1'
    searched_dc_page_term = search_term
    search_activated_dc = True

  elif search_code == '2':
    dc_cursor = DcAccessMgmt_db.search_by_name(search_term,int(pagenum),int(records_pages))
    dc_records = dc_cursor
    searched_dc_page_no = '2'
    searched_dc_page_term = search_term
    search_activated_dc = True

  recordsPerPage = int(dc_cursor[1])
  count_dcUser = int(dc_cursor[2])
  totalPages = int(dc_cursor[3])
  search_page_code = searched_dc_page_no
  search_page_term = searched_dc_page_term

  for u in dc_cursor[0]:
    dcInfo_list.append(u)

  dc_rec = DcAccessMgmt_db.get_dc_details_from_dc_db()
  for dc in dc_rec:
    dc_list.append(dc)
  
  search_activated_dc = False
  return render_template('DCform.html', dclist = dcInfo_list, 
                                        dc_info_list = dc_list, 
                                        user = session['username_access'], 
                                        totalPages = totalPages, 
                                        records_pages = recordsPerPage, 
                                        count_user = count_dcUser,
                                        search_code = search_page_code,
                                        search_term = search_page_term )

@app.route('/search_dc_records/<search_code>', methods=['POST'])
@login_required
def search_dc_Records(search_code):
  global dc_records
  global totalPages
  global recordsPerPage
  global count_dcUser
  global search_activated_dc
  global searched_dc_page_no
  global searched_dc_page_term

  global dc_num
  global dc_name

  global searchDC_num
  global searchDC_name
 
  global rPerPage
  global defaultPage

  dcInfo_list = []

  if int(search_code) == 1:
    dc_num = request.form['searchbynumber'].strip()
    dc_docs = DcAccessMgmt_db.search_by_id(dc_num, int(defaultPage), int(rPerPage))
    searched_dc_page_no = '1'
    searched_dc_page_term = dc_num

  if int(search_code) == 2:
    dc_name = request.form['searchbyname'].strip()
    dc_docs = DcAccessMgmt_db.search_by_name(dc_name,int(defaultPage),int(rPerPage))
    searched_dc_page_no = '2'
    searched_dc_page_term = dc_name

  for o in dc_docs[0]:
    dcInfo_list.append(o)
  dc_records = dcInfo_list
  
  recordsPerPage = int(dc_docs[1])
  count_dcUser = int(dc_docs[2])
  totalPages = int(dc_docs[3])
  
  search_activated_dc = True
  return redirect(url_for('dcWrapper'))

@app.route("/saveDC", methods=['POST'])
@login_required
def save_dc_records():
  userID = request.form['uid']
  contact_num = request.form['phone']
  editRecord = edit_record
  dc_emList = []
  dc_data = DcAccessMgmt_db.get_onedc_details(userID, contact_num)

  for d in dc_data:
    dc_emList.append(d)

  if dc_emList:
    flash('User exists... try with new one')
  else:
    dcInfo = dc_accessInfo.setDCData(editRecord)
    password_Un = dcInfo["password"]
    password_Encrypt=dc_accessInfo.sha_encryption(password_Un)
    dcInfo["password"] = password_Encrypt
    DcAccessMgmt_db.save_dc_details(dcInfo)
    password = password_Un
    phone = dcInfo['user_contact']
    send_to_DC(password,phone)
  return redirect(url_for('dcWrapper'))

@app.route("/updateDC", methods=['POST'])
@login_required
def update_dc_records():
  editRecord = edit_record
  dcInfo = dc_accessInfo.setDCData(editRecord)
  editRecord = False
  dc_Id=request.form['id']
  DcAccessMgmt_db.update_one_dc_record(dc_Id, dcInfo)
  return redirect(url_for('dcWrapper'))

@app.route("/editDC/<dc_id>", methods=['POST'])
@login_required
def edit_dc_records(dc_id):
  dc_ID = dc_id
  edit_record = True
  
  dc_recs = []
  dc_Info = DcAccessMgmt_db.get_one_dc_detail(dc_id)
  for d in dc_Info:
    dc_recs.append(d)
  dc_num = dc_recs[0]['org_id']

  dc_list = []
  dc_info = DcAccessMgmt_db.get_dc_details_from_dc_db()
  for dc in dc_info:
    dc_list.append(dc)
  return render_template('Dcedit.html', org_id = dc_num, dclist = dc_recs, dc_info_list = dc_list, user = session['username_access'])

@app.route('/send_DcSMS', methods=['POST'])
@login_required
def send_to_DC(password,phone):
  print("send_to_dcsms")
  sendSms.send_msg(password,phone)
  return redirect(url_for('dcWrapper'))

@app.route("/deleteDCUser/<dc_id>", methods=['POST'])
@login_required
def delete_DcUser_by_ID(dc_id):
  DcAccessMgmt_db.delete_a_DcUser(dc_id)
  return redirect(url_for('dcWrapper'))

#Reset for DC
@app.route("/resetDC/<dc_id>",methods = ['POST'])
@login_required
def reset_DC(dc_id):
  dc_emList = []
  dc_data = DcAccessMgmt_db.get_one_dc_detail(dc_id)
  for d in dc_data:
    dc_emList.append(d)
  new_password = dc_accessInfo.generate_password(4, 2)


  dcInfo = {}
  new_password_en = dc_accessInfo.sha_encryption(new_password)
  new_date =  datetime.datetime.now()
  date_time = new_date.strftime("%Y %b %d %a %I:%M:%S%p")

  dcInfo['password'] = new_password_en
  dcInfo['created_date'] = date_time

  DcAccessMgmt_db.update_one_password(dc_id, dcInfo)
  phone = dc_emList[0]['user_contact']
  send_to_DC(new_password, phone)
  flash('Successfully reset the password')
  return redirect(url_for('dcWrapper'))

# -------------------------------------------------------------------------------------------------------------------------
#Contractor Section
search_activated_con = False
con_records = []
searched_con_page_no = ''
searched_con_page_term = ''
totalPages = 0
recordsPerPage = 0
count_conUser = 0
con_num = 0
con_name = ''

@app.route("/Con")
@login_required
def conWrapper():
  global defaultPage
  global rPerPage
  global search_activated_con
  global con_records
  global searched_con_page_no
  global searched_con_page_term
  global totalPages
  global recordsPerPage
  global count_conUser

  con_info = []
  conInfo_list = []
  con_list = []
  search_page_code = ''
  search_page_term = ''

  
  if search_activated_con:
    conInfo_list = con_records
    search_page_code = searched_con_page_no
    search_page_term = searched_con_page_term
  else:
    con_cursor = ConAccessMgmt_db.get_con_details_paginated(int(defaultPage),int(rPerPage))
    
    recordsPerPage = int(con_cursor[1])
    count_conUser = int(con_cursor[2])
    totalPages = int(con_cursor[3])
    search_page_code = '0'
    search_page_term = 'all'

    for u in con_cursor[0]:
      conInfo_list.append(u)

  con_list = []
  con_info = ConAccessMgmt_db.get_con_details_from_con_db()
  for con in con_info:
    con_list.append(con)

  tech_list = []
  tech_cur = ConAccessMgmt_db.get_tech_details_from_con_db()
  for t in tech_cur:
    tech_list.append(t)
  print('technicians--------------------------------')
  print(tech_list)
  key_cons = []
  keycontact_cur = ConAccessMgmt_db.get_keyContacts_from_con_db()
  for kc in keycontact_cur:
    key_cons.append(kc)
  print('key contacts----------------------------')
  print(key_cons)

  search_activated_con = False
  return render_template('Conform.html', 
                          conlist = conInfo_list, 
                          con_info_list = con_list,
                          techlist = tech_list, 
                          keyCons = key_cons,
                          user = session['username_access'], 
                          totalPages = totalPages, 
                          records_pages = recordsPerPage, 
                          count_user = count_conUser,
                          search_code = search_page_code,
                          search_term = search_page_term )

@app.route("/Con_page/<pagenum>/<records_pages>/<search_code>/<search_term>", methods = ['POST'])
@login_required
def conWrapper_paginated(pagenum,records_pages,search_code,search_term):
  global defaultPage
  global rPerPage
  global search_activated_con
  global con_records
  global searched_con_page_no
  global searched_con_page_term

  global totalPages
  global recordsPerPage
  global count_conUser

  con_info = []
  conInfo_list = []
  con_list = []
  search_page_code = ''
  search_page_term = ''
  
  if search_code == '0':
    con_cursor = ConAccessMgmt_db.get_con_details_paginated(int(pagenum),int(records_pages))
    con_info = con_records
    searched_con_page_no = '0'
    searched_con_page_term = 'all'
    search_activated_con = False

  elif search_code == '1':
    con_cursor = ConAccessMgmt_db.search_by_id(search_term,int(pagenum),int(records_pages))
    con_records = con_cursor
    searched_con_page_no = '1'
    searched_con_page_term = search_term
    search_activated_con = True

  elif search_code == '2':
    con_cursor = ConAccessMgmt_db.search_by_name(search_term,int(pagenum),int(records_pages))
    con_records = con_cursor
    searched_con_page_no = '2'
    searched_con_page_term = search_term
    search_activated_con = True

  recordsPerPage = int(con_cursor[1])
  count_conUser = int(con_cursor[2])
  totalPages = int(con_cursor[3])
  search_page_code = searched_con_page_no
  search_page_term = searched_con_page_term

  for u in con_cursor[0]:
    conInfo_list.append(u)

  con_list = []
  con_info = ConAccessMgmt_db.get_con_details_from_con_db()
  for con in con_info:
    con_list.append(con)

  tech_list = []
  tech_cur = ConAccessMgmt_db.get_tech_details_from_con_db()
  for t in tech_cur:
    tech_list.append(t)
  
  search_activated_con = False
  return render_template('Conform.html', conlist = conInfo_list, 
                                        con_info_list = con_list,
                                        techlist = tech_list, 
                                        user = session['username_access'], 
                                        totalPages = totalPages, 
                                        records_pages = recordsPerPage, 
                                        count_user = count_conUser,
                                        search_code = search_page_code,
                                        search_term = search_page_term )

@app.route('/search_con_records/<search_code>', methods=['POST'])
@login_required
def search_con_Records(search_code):
  global con_records
  global totalPages
  global recordsPerPage
  global count_conUser
  global search_activated_con
  global searched_con_page_no
  global searched_con_page_term

  global con_num
  global con_name

  global searchCON_num
  global searchCON_name
 
  global rPerPage
  global defaultPage

  conInfo_list = []

  if int(search_code) == 1:
    con_num = request.form['searchbynumber'].strip()
    con_docs = ConAccessMgmt_db.search_by_id(con_num, int(defaultPage), int(rPerPage))
    searched_con_page_no = '1'
    searched_con_page_term = con_num

  if int(search_code) == 2:
    con_name = request.form['searchbyname'].strip()
    con_docs = ConAccessMgmt_db.search_by_name(con_name,int(defaultPage),int(rPerPage))
    searched_con_page_no = '2'
    searched_con_page_term = con_name

  for o in con_docs[0]:
    conInfo_list.append(o)
  con_records = conInfo_list
  
  recordsPerPage = int(con_docs[1])
  count_conUser = int(con_docs[2])
  totalPages = int(con_docs[3])
  
  search_activated_con = True
  return redirect(url_for('conWrapper'))

@app.route("/saveCon", methods=['POST'])
@login_required
def save_con_records():
  userID = request.form['uid']
  contact_num = request.form['phone']
  editRecord = edit_record
  con_emList = []
  con_data = ConAccessMgmt_db.get_one_con_details(userID, contact_num)
  for c in con_data:
    con_emList.append(c)
  if con_emList:
    flash('User exists... try with new one')
  else:
    ConInfo = contractor_accessInfo.setConData(editRecord)
    password_Un = ConInfo["password"]
    password_Encrypt=contractor_accessInfo.sha_encryption(password_Un)
    ConInfo["password"] = password_Encrypt
    ConAccessMgmt_db.save_con_details(ConInfo)
    password = password_Un
    phone = ConInfo['user_contact']
    send_to_con(password,phone)
  return redirect(url_for('conWrapper'))

@app.route("/updateCon", methods=['POST'])
@login_required
def update_con_records():
  editRecord = edit_record
  contractor_list = []
  Con_Info = contractor_accessInfo.setConData(editRecord)
  
  conID=request.form['id']
  ConAccessMgmt_db.update_con_user_record(conID, Con_Info)
  editRecord = False
  return redirect(url_for('conWrapper'))

@app.route("/editCon/<con_id>", methods=['POST'])
@login_required
def edit_con_records(con_id):
  con_ID = con_id
  edit_record = True

  con_recs = []
  con_info = ConAccessMgmt_db.get_con_user_detail(con_id)
  for c in con_info:
    con_recs.append(c)

  
  con_num = con_recs[0]['org_id']

  con_list = []
  con_info = ConAccessMgmt_db.get_con_details_from_con_db()
  for con in con_info:
    con_list.append(con)

  tech_list = []
  tech_cur = ConAccessMgmt_db.get_tech_details_from_con_db()
  for t in tech_cur:
    tech_list.append(t)

  key_cons = []
  keycontact_cur = ConAccessMgmt_db.get_keyContacts_from_con_db()
  for kc in keycontact_cur:
    key_cons.append(kc)

  return render_template('Conedit.html', org_id = con_num, 
                                        conlist = con_recs, 
                                        techList = tech_list,
                                        keyCons = key_cons,
                                        con_info_list = con_list, 
                                        user = session['username_access'])

@app.route('/send_ConSMS', methods=['POST'])
@login_required
def send_to_con(password,phone):
  print("send_to_consms")
  sendSms.send_msg(password,phone)
  return redirect(url_for('conWrapper'))

@app.route("/deleteConUser/<con_id>", methods=['POST'])
@login_required
def delete_conUser_by_ID(con_id):
  ConAccessMgmt_db.delete_a_conUser(con_id)
  return redirect(url_for('conWrapper'))

#Reset for Contractor
@app.route("/resetcon/<con_id>",methods = ['POST'])
@login_required
def reset_con(con_id):
  con_emList = []
  con_data = ConAccessMgmt_db.get_con_user_detail(con_id)
  for c in con_data:
    con_emList.append(c)
  new_password = contractor_accessInfo.generate_password(4, 2)
  new_password_en = contractor_accessInfo.sha_encryption(new_password)

  conInfo = {}
  new_date =  datetime.datetime.now()
  date_time = new_date.strftime("%Y %b %d %a %I:%M:%S%p")

  conInfo['password'] = new_password_en
  conInfo['created_date'] = date_time

  ConAccessMgmt_db.update_one_password(con_id, conInfo)
  phone = con_emList[0]['user_contact']
  send_to_con(new_password, phone)
  flash('Successfully reset the password')
  return redirect(url_for('conWrapper'))

@app.route('/get_key_contact')
@login_required
def get_key_contacts():
  technicians = ConAccessMgmt_db.get_tech_details_from_con_db()


# ------------------------------------------------------------------------------------------------------------------------
# ASC Section

search_activated_asc = False
asc_records = []
searched_asc_page_no = ''
searched_asc_page_term = ''
totalPages = 0
recordsPerPage = 0
count_ascUser = 0
asc_num = 0
asc_name = ''

# Door Center Section
@app.route("/ASC")
@login_required
def AscWrapper():
  global defaultPage
  global rPerPage
  global search_activated_asc
  global asc_records
  global searched_asc_page_no
  global searched_asc_page_term
  global totalPages
  global recordsPerPage
  global count_ascUser

  asc_info = []
  ascInfo_list = []
  asc_list = []
  org_Id = ''
  org_Name = ''
  search_page_code = ''
  search_page_term = ''

  
  if search_activated_asc:
    ascInfo_list = asc_records
    search_page_code = searched_asc_page_no
    search_page_term = searched_asc_page_term
  else:
    asc_cursor = ASC_AccessMgmt_db.get_asc_details_paginated(int(defaultPage),int(rPerPage))
    
    recordsPerPage = int(asc_cursor[1])
    count_ascUser = int(asc_cursor[2])
    totalPages = int(asc_cursor[3])
    search_page_code = '0'
    search_page_term = 'all'

    for u in asc_cursor[0]:
      ascInfo_list.append(u)

  
  asc_info = ASC_AccessMgmt_db.get_asc_details()
  for asc in asc_info:
    asc_list.append(asc)
  if asc_list:
    org_Id = config['org']['ORG_ID']
    org_Name = config['org']['ORG_NAME']
  else:
    org_Id = config['org']['ORG_ID']
    org_Name = config['org']['ORG_NAME']
    flash('No Central Facility user exists')

  

  
  search_activated_asc = False
  return render_template('ASCform.html', 
                          Asclist = ascInfo_list, 
                          asc_info_list = asc_list,
                          orgID = org_Id,
                          orgName = org_Name,
                          user = session['username_access'], 
                          totalPages = totalPages, 
                          records_pages = recordsPerPage, 
                          count_user = count_ascUser,
                          search_code = search_page_code,
                          search_term = search_page_term )

@app.route("/ASC_page/<pagenum>/<records_pages>/<search_code>/<search_term>", methods = ['POST'])
@login_required
def AscWrapper_paginated(pagenum,records_pages,search_code,search_term):
  global defaultPage
  global rPerPage
  global search_activated_asc
  global asc_records
  global searched_asc_page_no
  global searched_asc_page_term

  global totalPages
  global recordsPerPage
  global count_ascUser

  asc_info = []
  ascInfo_list = []
  asc_list = []
  org_Id = ''
  org_Name = ''
  search_page_code = ''
  search_page_term = ''
  
  if search_code == '0':
    asc_cursor = ASC_AccessMgmt_db.get_asc_details_paginated(int(pagenum),int(records_pages))
    asc_info = asc_records
    searched_asc_page_no = '0'
    searched_asc_page_term = 'all'
    search_activated_asc = False

  elif search_code == '1':
    asc_cursor = ASC_AccessMgmt_db.search_by_contact_number(search_term,int(pagenum),int(records_pages))
    asc_records = asc_cursor
    searched_asc_page_no = '1'
    searched_asc_page_term = search_term
    search_activated_asc = True

  elif search_code == '2':
    asc_cursor = ASC_AccessMgmt_db.search_by_first_name(search_term,int(pagenum),int(records_pages))
    asc_records = asc_cursor
    searched_asc_page_no = '2'
    searched_asc_page_term = search_term
    search_activated_asc = True

  recordsPerPage = int(asc_cursor[1])
  count_ascUser = int(asc_cursor[2])
  totalPages = int(asc_cursor[3])
  search_page_code = searched_asc_page_no
  search_page_term = searched_asc_page_term
  
  for u in asc_cursor[0]:
    ascInfo_list.append(u)

  
  asc_info = ASC_AccessMgmt_db.get_asc_details()
  for asc in asc_info:
    asc_list.append(asc)
  if asc_list: 
    org_Id = asc_list[0]['org_id']
    org_Name = asc_list[0]['org_name']
  else:
    flash('No Organisation Id Exist')
  
  search_activated_asc = False
  return render_template('ASCform.html', Asclist = ascInfo_list, 
                                        asc_info_list = asc_list,
                                        user = session['username_access'],
                                        orgID = org_Id,
                                        orgName = org_Name,
                                        totalPages = totalPages, 
                                        records_pages = recordsPerPage, 
                                        count_user = count_ascUser,
                                        search_code = search_page_code,
                                        search_term = search_page_term )

@app.route('/search_asc_records/<search_code>', methods=['POST'])
@login_required
def search_asc_Records(search_code):
  global asc_records
  global totalPages
  global recordsPerPage
  global count_ascUser
  global search_activated_asc
  global searched_asc_page_no
  global searched_asc_page_term

  global asc_num
  global asc_name

  global searchASC_num
  global searchASC_name
 
  global rPerPage
  global defaultPage

  ascInfo_list = []

  if int(search_code) == 1:
    asc_num = request.form['searchbynumber'].strip()
    asc_docs = ASC_AccessMgmt_db.search_by_contact_number(asc_num, int(defaultPage), int(rPerPage))
    searched_asc_page_no = '1'
    searched_asc_page_term = asc_num

  if int(search_code) == 2:
    asc_name = request.form['searchbyname'].strip()
    asc_docs = ASC_AccessMgmt_db.search_by_first_name(asc_name,int(defaultPage),int(rPerPage))
    searched_asc_page_no = '2'
    searched_asc_page_term = asc_name

  for o in asc_docs[0]:
    ascInfo_list.append(o)
  asc_records = ascInfo_list
  recordsPerPage = int(asc_docs[1])
  count_ascUser = int(asc_docs[2])
  totalPages = int(asc_docs[3])
  
  search_activated_asc = True
  return redirect(url_for('AscWrapper'))

@app.route("/saveAsc", methods=['POST'])
@login_required
def save_asc_records():
  userID = request.form['uid']
  contact_num = request.form['phone']
  editRecord = edit_record
  asc_emList = []
  asc_data = ASC_AccessMgmt_db.get_one_asc_details(userID, contact_num)
  for d in asc_data:
    asc_emList.append(d)
  if asc_emList:
    flash('User exists... try with new one')
  else:
    AscInfo = ASC_accessInfo.setAscData(editRecord)
    password_Un = AscInfo["password"]
    password_Encrypt=ASC_accessInfo.sha_encryption(password_Un)
    AscInfo["password"] = password_Encrypt
    ASC_AccessMgmt_db.save_asc_details(AscInfo)
    password = password_Un
    phone = AscInfo['user_contact']
    send_sms_asc(password,phone)
  return redirect(url_for('AscWrapper'))

@app.route("/updateAsc", methods=['POST'])
@login_required
def update_asc_records():
  editRecord = edit_record
  Asc_Info = ASC_accessInfo.setAscData(editRecord)
  editRecord = False
  ascID=request.form['id']
  ASC_AccessMgmt_db.update_asc_user_record(ascID, Asc_Info)
  return redirect(url_for('AscWrapper'))

@app.route("/editAsc/<asc_id>", methods=['POST'])
@login_required
def edit_asc_records(asc_id):
  global edit_record
  asc_ID = asc_id
  edit_record = True
  asc_list=[]
  asc_recs = []
  asc_info = ASC_AccessMgmt_db.get_asc_user_detail(asc_id)
  for asc in asc_info:
    asc_recs.append(asc)
  asc_num = asc_recs[0]['org_id']
  return render_template('ASCedit.html',org_id = asc_num, Asclist = asc_recs, user = session['username_access'])

@app.route('/send_ascSMS', methods=['POST'])
@login_required
def send_sms_asc(password,phone):
  print("send_to_ascsms")
  sendSms.send_msg(password,phone)
  return redirect(url_for('AscWrapper'))

@app.route("/deleteAscUser/<asc_id>", methods=['POST'])
@login_required
def delete_ascUser_by_ID(asc_id):
  ASC_AccessMgmt_db.delete_a_ascUser(asc_id)
  return redirect(url_for('AscWrapper'))

#Reset for ASC
@app.route("/resetasc/<asc_id>",methods = ['POST'])
@login_required
def reset_asc(asc_id):
  asc_emList = []
  asc_data = ASC_AccessMgmt_db.get_asc_user_detail(asc_id)
  for a in asc_data:
    asc_emList.append(a)
  new_password = contractor_accessInfo.generate_password(4, 2)
  new_password_en = ASC_accessInfo.sha_encryption(new_password)

  ascInfo = {}
  new_date =  datetime.datetime.now()
  date_time = new_date.strftime("%Y %b %d %a %I:%M:%S%p")

  ascInfo['password'] = new_password_en
  ascInfo['created_date'] = date_time

  ASC_AccessMgmt_db.update_one_password(asc_id, ascInfo)
  phone = asc_emList[0]['user_contact']
  send_sms_asc(new_password, phone)
  flash('Successfully reset the password')
  return redirect(url_for('AscWrapper'))

# ------------------------------------------------------------------------------------------------------------------------
# Retailers Section

search_activated_ret = False
ret_records = []
searched_ret_page_no = ''
searched_ret_page_term = ''
totalPages = 0
recordsPerPage = 0
count_retUser = 0
ret_num = 0
ret_name = ''

# Door Center Section
@app.route("/Ret")
@login_required
def RetailersWrapper():
  global defaultPage
  global rPerPage
  global search_activated_ret
  global ret_records
  global searched_ret_page_no
  global searched_ret_page_term
  global totalPages
  global recordsPerPage
  global count_retUser

  ret_info = []
  retInfo_list = []
  ret_list = []
  search_page_code = ''
  search_page_term = ''

  
  if search_activated_ret:
    retInfo_list = ret_records
    search_page_code = searched_ret_page_no
    search_page_term = searched_ret_page_term
  else:
    ret_cursor = Ret_AccessMgmt_db.get_ret_details_paginated(int(defaultPage),int(rPerPage))
    
    recordsPerPage = int(ret_cursor[1])
    count_retUser = int(ret_cursor[2])
    totalPages = int(ret_cursor[3])
    search_page_code = '0'
    search_page_term = 'all'

    for u in ret_cursor[0]:
      retInfo_list.append(u)

  
  ret_info = Ret_AccessMgmt_db.get_ret_details_from_ret_db()
  for r in ret_info:
    ret_list.append(r)
  
  search_activated_ret = False
  return render_template('Retform.html', 
                          Retlist = retInfo_list, 
                          ret_info_list = ret_list,
                          user = session['username_access'], 
                          totalPages = totalPages, 
                          records_pages = recordsPerPage, 
                          count_user = count_retUser,
                          search_code = search_page_code,
                          search_term = search_page_term )

@app.route("/Ret_page/<pagenum>/<records_pages>/<search_code>/<search_term>", methods = ['POST'])
@login_required
def RetailersWrapper_paginated(pagenum,records_pages,search_code,search_term):
  global defaultPage
  global rPerPage
  global search_activated_ret
  global ret_records
  global searched_ret_page_no
  global searched_ret_page_term

  global totalPages
  global recordsPerPage
  global count_retUser

  ret_info = []
  retInfo_list = []
  ret_list = []
  search_page_code = ''
  search_page_term = ''
  
  if search_code == '0':
    ret_cursor = Ret_AccessMgmt_db.get_ret_details_paginated(int(pagenum),int(records_pages))
    ret_info = ret_records
    searched_ret_page_no = '0'
    searched_ret_page_term = 'all'
    search_activated_ret = False

  elif search_code == '1':
    ret_cursor = Ret_AccessMgmt_db.search_by_id(search_term,int(pagenum),int(records_pages))
    ret_records = ret_cursor
    searched_ret_page_no = '1'
    searched_ret_page_term = search_term
    search_activated_ret = True

  elif search_code == '2':
    ret_cursor = Ret_AccessMgmt_db.search_by_name(search_term,int(pagenum),int(records_pages))
    ret_records = ret_cursor
    searched_ret_page_no = '2'
    searched_ret_page_term = search_term
    search_activated_ret = True

  recordsPerPage = int(ret_cursor[1])
  count_retUser = int(ret_cursor[2])
  totalPages = int(ret_cursor[3])
  search_page_code = searched_ret_page_no
  search_page_term = searched_ret_page_term
  
  for u in ret_cursor[0]:
    retInfo_list.append(u)

  
  
  ret_info = Ret_AccessMgmt_db.get_ret_details_from_ret_db()
  for r in ret_info:
    ret_list.append(r)
  
  search_activated_ret = False
  return render_template('Retform.html', Retlist = retInfo_list, 
                                        ret_info_list = ret_list,
                                        user = session['username_access'], 
                                        totalPages = totalPages, 
                                        records_pages = recordsPerPage, 
                                        count_user = count_retUser,
                                        search_code = search_page_code,
                                        search_term = search_page_term )

@app.route('/search_ret_records/<search_code>', methods=['POST'])
@login_required
def search_ret_Records(search_code):
  global ret_records
  global totalPages
  global recordsPerPage
  global count_retUser
  global search_activated_ret
  global searched_ret_page_no
  global searched_ret_page_term

  global ret_num
  global ret_name

  global searchRET_num
  global searchRET_name
 
  global rPerPage
  global defaultPage

  retInfo_list = []

  if int(search_code) == 1:
    ret_num = request.form['searchbynumber'].strip()
    ret_docs = Ret_AccessMgmt_db.search_by_id(ret_num, int(defaultPage), int(rPerPage))
    searched_ret_page_no = '1'
    searched_ret_page_term = ret_num

  if int(search_code) == 2:
    ret_name = request.form['searchbyname'].strip()
    ret_docs = Ret_AccessMgmt_db.search_by_name(ret_name,int(defaultPage),int(rPerPage))
    searched_ret_page_no = '2'
    searched_ret_page_term = ret_name

  for o in ret_docs[0]:
    retInfo_list.append(o)
  ret_records = retInfo_list
  
  recordsPerPage = int(ret_docs[1])
  count_retUser = int(ret_docs[2])
  totalPages = int(ret_docs[3])
  
  search_activated_ret = True
  return redirect(url_for('RetailersWrapper'))


@app.route("/saveRet", methods=['POST'])
@login_required
def save_ret_records():
  userID = request.form['uid']
  contact_num = request.form['phone']
  editRecord = edit_record
  ret_emList = []
  ret_data = Ret_AccessMgmt_db.get_one_ret_details(userID, contact_num)
  for r in ret_data:
    ret_emList.append(r)
  if ret_emList:
    flash('User exists... try with new one')
  else:
    RetInfo = retailer_accessInfo.setRetData(editRecord)
    password_Un = RetInfo["password"]
    password_Encrypt=retailer_accessInfo.sha_encryption(password_Un)
    RetInfo["password"] = password_Encrypt
    Ret_AccessMgmt_db.save_ret_details(RetInfo)
    password = password_Un
    phone = RetInfo['user_contact']
    send_sms_ret(password,phone)
  return redirect(url_for('RetailersWrapper'))

@app.route("/updateRet", methods=['POST'])
@login_required
def update_ret_records():
  editRecord = edit_record
  Ret_Info = retailer_accessInfo.setRetData(editRecord)
  editRecord = False
  retID=request.form['id']
  Ret_AccessMgmt_db.update_ret_user_record(retID, Ret_Info)
  return redirect(url_for('RetailersWrapper'))

@app.route("/editRet/<ret_id>", methods=['POST'])
@login_required
def edit_ret_records(ret_id):
  global edit_record
  ret_ID = ret_id
  edit_record = True

  ret_recs = []
  ret_info = Ret_AccessMgmt_db.get_ret_user_detail(ret_id)
  for r in ret_info:
    ret_recs.append(r)
  ret_num = ret_recs[0]['org_id']
  
  ret_list = []
  ret_docs = Ret_AccessMgmt_db.get_ret_details_from_ret_db()
  for r in ret_docs:
    ret_list.append(r)
  return render_template('Retedit.html',org_id = ret_num, ret_info_list = ret_list, Retlist = ret_recs, user = session['username_access'])

@app.route('/send_retSMS', methods=['POST'])
@login_required
def send_sms_ret(password,phone):
  print("send_to_retsms")
  sendSms.send_msg(password,phone)
  return redirect(url_for('RetailersWrapper'))

@app.route("/deleteRetUser/<ret_id>", methods=['POST'])
@login_required
def delete_RetUser_by_ID(ret_id):
  Ret_AccessMgmt_db.delete_a_retUser(ret_id)
  return redirect(url_for('RetailersWrapper'))

@app.route("/resetRet/<ret_id>",methods = ['POST'])
@login_required
def reset_ret(ret_id):
  ret_emList = []
  ret_data = Ret_AccessMgmt_db.get_ret_user_detail(ret_id)
  for d in ret_data:
    ret_emList.append(d)
  new_password = retailer_accessInfo.generate_password(4, 2)
  new_password_en = retailer_accessInfo.sha_encryption(new_password)

  retInfo = {}
  new_date =  datetime.datetime.now()
  date_time = new_date.strftime("%Y %b %d %a %I:%M:%S%p")

  retInfo['password'] = new_password_en
  retInfo['created_date'] = date_time

  Ret_AccessMgmt_db.update_one_password(ret_id, retInfo)
  phone = ret_emList[0]['user_contact']
  send_sms_ret(new_password, phone)
  flash('Successfully reset the password')
  return redirect(url_for('dcWrapper'))


#-----------------------------------------------------------------------------------------------------------------
# Login Section
@app.route("/logout/")
@login_required
def logout():
  session.clear()
  print('you have logged out')
  return redirect(url_for('login'))

@app.route("/login/")
def login():
  user_exists_flag = False
  if 'username_access' in session:
    user_exists_flag = True
    return redirect(url_for('index'))
  else:
    return render_template('login.html', user = '', user_exists = user_exists_flag) 

def sha_encryption(un_encrypted_password):
    encrypted_password = sha256_crypt.encrypt(un_encrypted_password)
    return encrypted_password 

@app.route("/login/attempt", methods=['POST'])
def login_attempt():
    login_id = request.form['id']
    print(login_id)
    login_pass = request.form['pass']
    cursor = Super_userAccessMgmt_db.search_authorization_by_id(login_id)
    db_id = ''
    db_pass = ''
    db_auth_data = {}
    incorrect_pass_flag = False
    for c in cursor:
        db_auth_data = c
    if db_auth_data:
        print("username exist")
        if sha256_crypt.verify(login_pass, db_auth_data['password']):
            print('password matches')
            session['username_access'] = db_auth_data['first_name']
            session['fullname'] = db_auth_data['first_name'] + " " + db_auth_data['last_name'] 
            session.pop('_flashes', None)
        else:
            print('incorrect pass')
            incorrect_pass_flag = True
            flash('incorrect user credentials')
    else:
        print("doesn't exist")
        incorrect_pass_flag = True
        flash('incorrect user credentials')
    return redirect(url_for('login'))
# ---------------------------------------------------------------------------------------------------------


if __name__ == '__main__':
  app.run(debug=True)

