/****** Script for SelectTopNRows command from SSMS  ******/

use MITACOSQL;  
EXEC sp_execute_external_script  
@language =N'Python',
@script=N'
import sys
import datetime
import frappeclient_post
import frappeclient_get
from frappeclient import FrappeClient
import pandas as pd
from pandas import DataFrame
#For ERPNext login
url = "https://erp.ncsystemconsulting.com"
#username = "erpnext_api@ncsystemconsulting.com"
username = "erpnext_api@ncsystemconsulting.com"
password = "rgmDaNang12345"
conn = FrappeClient(url, username, password)
new_client =frappeclient_post.FrappeClient(url,username,password)
get_client =frappeclient_get.FrappeClient(url,username,password)
frappeClient = FrappeClient(url, username, password)
#To pass parameters to ERPNext
df = pd.DataFrame(InputDataSet, columns=["empid","ctime","deviceid","inout", "ptime"])
for ind in df.index: 
	  if "R" in df["empid"][ind]:
		emp_num = df["empid"][ind]
	  else:
		emp_num = "R" + df["empid"][ind]
		print("Non standard employee ID: ", df["empid"][ind])
	  name = frappeClient.get_value("Employee", "name", {"employee_number": emp_num})
	  if name == None:
	    print("No Record found in EPR HR: " + df["empid"][ind])
	  else:
		data = {"doctype":"Employee Checkin","employee":name[''name''],
		"time":df["ctime"][ind],"device_id":df["deviceid"][ind],
		"log_type":df["inout"][ind],"time_only":df["ptime"][ind],}
	  #print(df.index)
	  #print(ind)
		#print("Trying to added: ", data)
		try:
			new_client.insert(data)
		except Exception as e:
			print("Something wrong inserting: ", e, " data: ", data)
	  #else:
	  #print("Record added: ", data)
',
@input_data_1 =  N'SELECT DISTINCT MaNhanVien as empid, 
case when
(CONVERT(TIME, GioCham) < ''7:15'' and CONVERT(TIME, GioCham) > ''6:45'')
then convert(varchar(20), convert(date, GioCham)) +'' 07:16:'' 
+ convert(varchar(3), datepart(second, GioCham))
when
(CONVERT(TIME, GioCham) > ''17:15'' and CONVERT(TIME, GioCham) < ''17:30'')
then convert(varchar(20), convert(date, GioCham)) +'' 17:14:'' 
+ convert(varchar(3), datepart(second, GioCham)) 
when
(CONVERT(TIME, GioCham) > ''12:00'' and CONVERT(TIME, GioCham) < ''12:11'')
then convert(varchar(20), convert(date, GioCham)) +'' 12:00:'' 
+ convert(varchar(3), datepart(second, GioCham)) 
when
(CONVERT(TIME, GioCham) > ''12:11'' and CONVERT(TIME, GioCham) < ''12:15'')
then convert(varchar(20), convert(date, GioCham)) +'' 12:15:'' 
+ convert(varchar(3), datepart(second, GioCham)) 
else
convert(varchar(20),GioCham,120) end as ctime, 
convert(varchar(8),CONVERT(TIME, GioCham)) as ptime,
TenMay as deviceid,
-- Checkin Checkout rules
case when 
(CONVERT(TIME, GioCham) > ''6:14'' and CONVERT(TIME, GioCham) < ''7:31'') or
(CONVERT(TIME, GioCham) > ''12:14'' and CONVERT(TIME, GioCham) <''12:31'')
then ''IN'' 
when 
(CONVERT(TIME, GioCham) > ''16:59'' and CONVERT(TIME, GioCham) <''17:45'') or
(CONVERT(TIME, GioCham) > ''11:45'' and CONVERT(TIME, GioCham) <''12:15'')
then''OUT'' 
else ''UNKNOWN'' end as inout  
from CheckInOut inner join NHANVIEN 
on CheckInOut.MaChamCong=NHANVIEN.MaChamCong
where convert(date, GioCham) >= ''2020-06-01''
and convert(date, GioCham) <= ''2020-06-01''
-- and MaNhanVien = ''R00058''
order by ctime DESC
'