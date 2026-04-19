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

def setRetData(editRecord):
  RetInfo = {}
  ret_info = []
  ret_info = request.form['Ret_list'].split(" - ")
  org_id  = ret_info[0]
  org_name= ret_info[1]
  user_id = request.form['uid']
  first_name = request.form['fname']
  last_name = request.form['lname']
  user_type = request.form['utype']
  user_contact =  request.form['phone']
  currentDT = datetime.datetime.now()
  date_time = currentDT.strftime("%Y %b %d %a %I:%M:%S%p")

  #set data to the Empty list
  RetInfo["org_id"]=org_id.strip()
  RetInfo["org_name"]=org_name.strip()
  RetInfo["user_id"]=user_id.strip()
  RetInfo["first_name"]=first_name.strip()
  RetInfo["last_name"]=last_name.strip()
  RetInfo["user_type"]=user_type.strip() 
  RetInfo["user_contact"]=user_contact.strip()
  if not editRecord:
    Password_Un = generate_password(4,2)
    RetInfo["password"]=Password_Un.strip()
  RetInfo["created_date"] = date_time.strip()

  return RetInfo
