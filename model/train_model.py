import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
from sklearn.metrics import confusion_matrix, classification_report
import joblib

matches = pd.read_csv("data/clean_matches.csv")

print(matches.head())

X = matches.drop(["Result", "home_team_goal", "away_team_goal"], axis=1)
y = matches["Result"]

print(X.shape)
print(y.shape)

label_encoder = LabelEncoder()

X["season"] = label_encoder.fit_transform(X["season"])
# Convert date into useful features
X["date"] = pd.to_datetime(X["date"])

X["year"] = X["date"].dt.year
X["month"] = X["date"].dt.month
X["day_of_week"] = X["date"].dt.dayofweek

# Remove original date column
X = X.drop("date", axis=1)

# Fill missing values with column averages
X_means = X.mean()
X = X.fillna(X_means)
joblib.dump(X_means, "model/feature_means.pkl")

print(X.isnull().sum())

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42
)

model = RandomForestClassifier()
model.fit(X_train, y_train)
joblib.dump(model, "model/football_model.pkl")
joblib.dump(label_encoder, "model/season_encoder.pkl")
joblib.dump(X.columns.tolist(), "model/model_features.pkl")

print("Model saved successfully!")

importances = model.feature_importances_

feature_importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": importances
})

feature_importance = feature_importance.sort_values(
    by="Importance",
    ascending=False
)

print(feature_importance)


# Make predictions on test data
y_pred = model.predict(X_test)

# Calculate accuracy
accuracy = accuracy_score(y_test, y_pred)

print("Model Accuracy:", accuracy)

print(confusion_matrix(y_test, y_pred))

print(classification_report(y_test, y_pred))