import nbformat as nbf
nb = nbf.v4.new_notebook()

nb['cells'] = [
    nbf.v4.new_markdown_cell("## Heart Disease Analysis\nThis notebook contains the exploratory data analysis, visualizations, and model comparison for Heart Disease prediction."),
    
    nbf.v4.new_markdown_cell("### 1. Import Libraries"),
    nbf.v4.new_code_cell("import pandas as pd\nimport numpy as np\nimport matplotlib.pyplot as plt\nimport seaborn as sns\nimport warnings\nwarnings.filterwarnings('ignore')\n\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.tree import DecisionTreeClassifier\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.naive_bayes import GaussianNB\nfrom sklearn.metrics import accuracy_score"),
    
    nbf.v4.new_markdown_cell("### 2. Load Dataset"),
    nbf.v4.new_code_cell("df = pd.read_csv('../data/heart_disease_data.csv')\ndf.head()"),
    
    nbf.v4.new_markdown_cell("### 3. Exploratory Data Analysis (EDA) & Visualization"),
    nbf.v4.new_code_cell("print(df.info())\nprint('\\nMissing Values:')\nprint(df.isnull().sum())\nprint('\\nTarget Distribution:')\nprint(df['target'].value_counts())"),
    nbf.v4.new_code_cell("fig, axes = plt.subplots(1, 2, figsize=(14, 5))\ntarget_counts = df['target'].value_counts()\naxes[0].pie(target_counts, labels=['Heart Disease', 'No Heart Disease'], autopct='%1.1f%%', colors=['#e74c3c', '#2ecc71'], startangle=90, explode=(0.05, 0))\naxes[0].set_title('Target Distribution')\n\ndf[df['target'] == 1]['age'].hist(bins=20, alpha=0.7, color='#e74c3c', ax=axes[1], label='Heart Disease')\ndf[df['target'] == 0]['age'].hist(bins=20, alpha=0.7, color='#2ecc71', ax=axes[1], label='No Disease')\naxes[1].set_title('Age Distribution by Target')\naxes[1].legend()\nplt.show()"),
    nbf.v4.new_code_cell("plt.figure(figsize=(12, 8))\nsns.heatmap(df.corr(), annot=True, cmap='coolwarm', fmt='.2f')\nplt.title('Feature Correlation Matrix')\nplt.show()"),
    
    nbf.v4.new_markdown_cell("### 4. Data Preparation & Model Training for Comparison"),
    nbf.v4.new_code_cell("X = df.drop('target', axis=1)\ny = df['target']\n\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\n\nscaler = StandardScaler()\nX_train_scaled = scaler.fit_transform(X_train)\nX_test_scaled = scaler.transform(X_test)\n\nmodels = {\n    'Logistic Regression': LogisticRegression(),\n    'Decision Tree': DecisionTreeClassifier(random_state=42),\n    'Random Forest': RandomForestClassifier(random_state=42),\n    'Naive Bayes': GaussianNB()\n}\n\nresults = {}\nfor name, model in models.items():\n    model.fit(X_train_scaled, y_train)\n    preds = model.predict(X_test_scaled)\n    results[name] = accuracy_score(y_test, preds)"),
    
    nbf.v4.new_markdown_cell("### 5. Model Accuracy Comparison"),
    nbf.v4.new_code_cell("names = list(results.keys())\naccs = list(results.values())\n\nplt.figure(figsize=(8, 5))\nbars = plt.bar(names, accs, color='#3498db', edgecolor='white')\nplt.ylim(0.5, 1.0)\nplt.ylabel('Accuracy')\nplt.title('Model Accuracy Comparison')\n\nfor bar, acc in zip(bars, accs):\n    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, f'{acc:.3f}', ha='center', va='bottom')\n\nplt.show()")
]

with open('notebooks/heart_analysis.ipynb', 'w') as f:
    nbf.write(nb, f)
