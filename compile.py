import pandas as pd 
import matplotlib.pyplot as plt 
import seaborn as sns 
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_percentage_error
final_data = pd.read_csv('FinalData.csv')
weather = pd.read_csv('merged_weather.csv')
final_data['time'] = pd.to_datetime(final_data['time'], utc=True)
final_data = final_data[final_data['time']<='2026-07-12']
weather['time'] = pd.to_datetime(weather['time'],utc=True)
final_df = pd.merge(final_data,weather,on='time',how='inner')
final_df = final_df[final_df['region'] == 'North']
final_df.set_index('time')
final_df['Year'] = final_df['time'].dt.year
final_df['Month'] = final_df['time'].dt.month
final_df['Day'] = final_df['time'].dt.day
final_df['DOW'] = final_df['time'].dt.day_of_week
target_index = len(final_df)-25
# final_df['roll_avg_5'] = final_df['load'].rolling(5).mean()
# final_df['roll_avg_10'] = final_df['load'].rolling(10).mean()
# final_df['roll_avg_50'] = final_df['load'].rolling(50).mean()
# final_df['roll_avg_100'] = final_df['load'].rolling(100).mean()
#######################################################################################################################################################
def train(lag,final_df,payload):
    final_df['Target Load'] = final_df['load'].shift(-lag)
    final_df = final_df.dropna(subset=['Target Load'])
    X = final_df.drop(columns=['Target Load','time', 'region','timeInterval.end','timeInterval.resolution'])
    y = final_df['Target Load']
    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=.2,random_state=42,shuffle=False)
    reg = xgb.XGBRegressor(n_estimators = 1000)
    reg.fit(X_train,y_train)
    predictions = reg.predict(X_test)
    mape = mean_absolute_percentage_error(y_test,predictions)
    print(f'For Look ahead: {lag}, the MAPE is {mape*100}')
    return(reg.predict(payload))
payload = final_df.drop(columns=['time', 'region','timeInterval.end','timeInterval.resolution'])
payload = payload.iloc[[target_index]]
X_axis=final_df['time'].iloc[target_index+1:]
plot_1=final_df['load'].iloc[target_index+1:]
predicted_plot_points =[]
for i in range(24):
    predicted_plot_points.append(train(i+1,final_df,payload))
plt.figure(figsize=(15, 5))
x_time = final_df['time'].iloc[target_index:]
plt.plot(X_axis, plot_1.values, label='Actual', alpha=0.7)
plt.plot(X_axis, predicted_plot_points, label='Predicted', alpha=0.7, linestyle='--')
plt.legend()
plt.xlabel('Time')
plt.ylabel('Load')
plt.title('Actual vs Predicted Load Over Time')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()