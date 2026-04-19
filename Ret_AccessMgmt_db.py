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
  con = MongoClient('mongodb+srv://'+config['database']['USERNAME']+':'+config['database']['PASSWORD']+'@'+config['database']['HOST']+'/'+config['Auth_ret']['DB_NAME']+'?retryWrites=true&w=majority')
  db = con.Authorization
  col = db.retailers

def get_ret_details():
  global col
  connect_db()
  retdata_from_db = col.find({})
  return retdata_from_db

def get_ret_details_paginated(pageNum, recordsPerPage):
  global col
  connect_db()
  page_no = pageNum
  rec_per_page = recordsPerPage
  count_retUser = col.count()
  total_pages = (count_retUser + rec_per_page - 1)//rec_per_page
  retdata_from_db = col.find({}).skip(page_no*rec_per_page).limit(rec_per_page)
  return [retdata_from_db,rec_per_page,count_retUser,total_pages]

def save_ret_details(retInfo):
  global col
  connect_db()
  col.insert(retInfo)
  return "saved Successfully"

def get_ret_user_detail(ret_id):
  global col
  connect_db()
  retdata_from_db = col.find({"_id": ObjectId(ret_id)})
  return retdata_from_db

def update_ret_user_record(retID, retInfo):
  global col
  connect_db()
  col.update_one({"_id": ObjectId(retID)}, {'$set' :{'org_id':retInfo["org_id"],
                                                     'org_name':retInfo["org_name"],
                                                     'user_id':retInfo["user_id"],
                                                     'first_name':retInfo["first_name"],
                                                     'last_name':retInfo["last_name"],  
                                                     'user_type':retInfo["user_type"],
                                                     'user_contact':retInfo["user_contact"]
                                                         } })
  return


def search_by_id(search_term, pagenum, records_pages):
  global col
  connect_db()
  page_no = pagenum
  rec_per_page = records_pages
  count_retUser = col.count({'org_id':str(search_term)})
  total_pages = (count_retUser + rec_per_page - 1)//rec_per_page
  searched_data = col.find({'org_id':str(search_term)}).skip(page_no*rec_per_page).limit(rec_per_page)
  return [searched_data, rec_per_page, count_retUser, total_pages]

def search_by_name(search_term, pagenum, records_pages):
  global col
  connect_db()
  page_no = pagenum
  rec_per_page = records_pages
  count_retUser = col.count({'org_name':str(search_term)})
  total_pages = (count_retUser + rec_per_page - 1)//rec_per_page
  searched_data = col.find({'org_name':str(search_term)}).skip(page_no*rec_per_page).limit(rec_per_page)
  return [searched_data, rec_per_page, count_retUser, total_pages]

def delete_a_retUser(ret_id):
  global col
  connect_db()
  col.remove({"_id": ObjectId(ret_id)})
  return "Deleted Successfully"


def update_one_password(ret_id, retInfo):
  global col
  connect_db()
  col.update_one({"_id": ObjectId(ret_id)}, {'$set' :{'password':retInfo["password"],
                                                    'created_date':retInfo["created_date"]
                                                    } })
  return

def get_one_ret_details(userID, contact_num):
  global col
  connect_db()
  retinfo_from_db = col.find({'$or': [ { "user_id": str(userID) }, { "user_contact": str(contact_num)} ]})
  return retinfo_from_db

def connect_ret_info_db():
  global con_ret_info
  global db_ret_info
  global col_ret_info
  con_ret_info = MongoClient('mongodb+srv://Sourav:l9EG8ULwylphgjHS@nexusfieldservice.axvp7.mongodb.net/ASC_Cloud?retryWrites=true&w=majority')
  db_ret_info = con_ret_info.ASC_Cloud
  col_ret_info = db_ret_info.retailer_info

def get_ret_details_from_ret_db():
  global col_ret_info
  connect_ret_info_db()
  retInfo_from_db = col_ret_info.find({})
  return retInfo_from_db