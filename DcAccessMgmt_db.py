from pymongo import MongoClient
import datetime
import sys

from bson.objectid import ObjectId

from configparser import ConfigParser
import configparser

config = configparser.ConfigParser()
config.read('config.ini')

global con
global db
global col

def connect_db():
  global con
  global db
  global col
  con = MongoClient('mongodb+srv://'+config['database']['USERNAME']+':'+config['database']['PASSWORD']+'@'+config['database']['HOST']+'/'+config['Auth_dc']['DB_NAME']+'?retryWrites=true&w=majority')
  db = con.Authorization
  col = db.door_center

def get_dc_details():
  global col
  connect_db()
  dcbasicinfo_from_db = col.find({})
  return dcbasicinfo_from_db

def get_dc_details_paginated(pageNum, recordsPerPage):
  global col
  connect_db()
  page_no = pageNum
  rec_per_page = recordsPerPage
  count_dcUser = col.count()
  total_pages = (count_dcUser + rec_per_page - 1)//rec_per_page
  dcbasicinfo_from_db = col.find({}).skip(page_no*rec_per_page).limit(rec_per_page)
  return [dcbasicinfo_from_db,rec_per_page,count_dcUser,total_pages]

def save_dc_details(dcInfo):
  global col
  connect_db()
  col.insert(dcInfo)
  return "saved Successfully"

def get_one_dc_detail(dc_id):
  global col
  connect_db()
  dcbdata_from_db = col.find({"_id": ObjectId(dc_id)})
  return dcbdata_from_db


def update_one_dc_record(dc_Id, dcInfo):
  global col
  connect_db()
  col.update_one({"_id": ObjectId(dc_Id)}, {'$set' :{'org_id':dcInfo["org_id"],
                                                     'org_name':dcInfo["org_name"],
                                                     'user_id':dcInfo["user_id"],
                                                     'first_name':dcInfo["first_name"],
                                                     'last_name':dcInfo["last_name"],  
                                                     'user_type':dcInfo["user_type"],
                                                     'user_contact':dcInfo["user_contact"]
                                                         } })
  return

def search_by_id(search_term, pagenum, records_pages):
  global col
  connect_db()
  page_no = pagenum
  rec_per_page = records_pages
  count_dcUser = col.count({'org_id':str(search_term)})
  total_pages = (count_dcUser + rec_per_page - 1)//rec_per_page
  searched_data = col.find({'org_id':str(search_term)}).skip(page_no*rec_per_page).limit(rec_per_page)
  return [searched_data, rec_per_page, count_dcUser, total_pages]

def search_by_name(search_term, pagenum, records_pages):
  global col
  connect_db()
  page_no = pagenum
  rec_per_page = records_pages
  count_dcUser = col.count({'org_name':str(search_term)})
  total_pages = (count_dcUser + rec_per_page - 1)//rec_per_page
  searched_data = col.find({'org_name':str(search_term)}).skip(page_no*rec_per_page).limit(rec_per_page)
  return [searched_data, rec_per_page, count_dcUser, total_pages]

def delete_a_DcUser(dc_id):
  global col
  connect_db()
  col.remove({"_id": ObjectId(dc_id)})
  return "Deleted Successfully"

def update_one_password(dc_id, dcInfo):
  global col
  connect_db()
  col.update_one({"_id": ObjectId(dc_id)}, {'$set' :{'password':dcInfo["password"],
                                                     'created_date':dcInfo["created_date"]
                                                     } })
  return

def get_onedc_details(userID, contact_num):
  global col
  connect_db()
  dcbasicinfo_from_db = col.find({'$or': [ { "user_id": str(userID) }, { "user_contact": str(contact_num)} ]})
  return dcbasicinfo_from_db

global con_dc_info
global db_dc_info
global col_dc_info

def connectdcInfo_db():
  global con_dc_info
  global db_dc_info
  global col_dc_info
  con_dc_info = MongoClient('mongodb+srv://Sourav:l9EG8ULwylphgjHS@nexusfieldservice.axvp7.mongodb.net/ASC_Cloud?retryWrites=true&w=majority')
  db_dc_info = con_dc_info.ASC_Cloud
  col_dc_info = db_dc_info.dcbasic_info

def get_dc_details_from_dc_db():
  global col_dc_info
  connectdcInfo_db()
  dcInfo_from_db = col_dc_info.find({})
  return dcInfo_from_db