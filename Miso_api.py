########### Python 3.2 #############
import urllib.request, json
from datetime import date, timedelta
import pandas as pd 
import time 
def send_api(dte):
    try:
        url = "https://apim.misoenergy.org/lgi/v1/real-time/"+dte+"/demand/actual?geoResolution=region&pageNumber=1&timeResolution=hourly"
        hdr ={
        'Cache-Control': 'no-cache',
        'Ocp-Apim-Subscription-Key': '',
        }

        req = urllib.request.Request(url, headers=hdr)
        req.get_method = lambda: 'GET'
        response = urllib.request.urlopen(req)
        print(response.getcode())
        return response
    except Exception as e:
        print(e)
start_dte = date(2024,1,1)
converted_dte = start_dte.strftime("%Y-%m-%d")
value  = send_api(converted_dte)
parsed_json = json.loads(value.read())
records = parsed_json['data']
df1 = pd.json_normalize(records)
df1.to_csv('FinalData.csv',index=False)
while start_dte <= date(2026,7,17):
    time.sleep(.5)
    print('Fetching',start_dte)
    converted_dte = start_dte.strftime("%Y-%m-%d")
    value  = send_api(converted_dte)
    parsed_json = json.loads(value.read())
    records = parsed_json['data']
    df2 = pd.json_normalize(records)
    df2.to_csv('FinalData.csv',mode='a',header=False,index=False)
    start_dte = start_dte + timedelta(days=1)