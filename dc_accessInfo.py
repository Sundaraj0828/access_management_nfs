from flask import request
from passlib.hash import sha256_crypt
import random
import string
import datetime
import time

def generate_password(letters_count, digits_count):
  sample_str = ''.join((random.choice(string.ascii_letters) for i in range(letters_count)))
  sample_str += ''.join((random.choice(string.digits) for i in range(digits_count)))
  sample_list = list(sample_str)
  final_string = ''.join(sample_list)
  return final_string

def sha_encryption(un_encrypted_password):
  encrypted_password = sha256_crypt.encrypt(un_encrypted_password)
  return encrypted_password

def setDCData(editRecord):
  dcInfo = {}

  # org_id = request.form['oid']
  dc_info = []
  dc_info = request.form['DC_list'].split(" - ")
  org_id  = dc_info[0]
  org_name= dc_info[1]
  user_id = request.form['uid']
  first_name = request.form['fname']
  last_name = request.form['lname']
  user_type = request.form['utype']  
  user_contact =  request.form['phone']

  currentDT = datetime.datetime.now()
  date_time = currentDT.strftime("%Y %b %d %a %I:%M:%S%p")

  #set data to the Empty list
  dcInfo["org_id"]=org_id.strip()
  dcInfo["org_name"]=org_name.strip()
  dcInfo["user_id"]=user_id.strip()
  dcInfo["first_name"]=first_name.strip()
  dcInfo["last_name"]=last_name.strip()
  dcInfo["user_type"]=user_type.strip()
  dcInfo["user_contact"]=user_contact.strip()
  if not editRecord:
    Password_Un = generate_password(4,2)
    dcInfo["password"]=Password_Un.strip()
  dcInfo["created_date"] = date_time.strip()

  return dcInfo
