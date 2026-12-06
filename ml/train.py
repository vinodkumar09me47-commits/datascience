from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.metrics import average_precision_score, precision_score, recall_score, f1_score, roc_auc_score, precision_recall_curve
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from xgboost import XGBClassifier
import joblib

def load_training_data(root):
    train = pd.read_csv(root / 'data/features/train.csv', parse_dates=['timestamp'])
    val = pd.read_csv(root / 'data/features/validation.csv', parse_dates=['timestamp'])
    target = 'failure_next_7_days'
    features = [c for c in train.columns if c not in ['truck_id','timestamp',target]]
    if set(train[target].unique()) != {0,1} or set(val[target].unique()) != {0,1}:
        raise ValueError('Both splits require binary labels')
    return train, val, features

def train_baselines(root):
    train, val, features = load_training_data(root)
    target = 'failure_next_7_days'
    X_train, y_train = train[features], train[target].astype(int)
    X_val, y_val = val[features], val[target].astype(int)
    out = root / 'models'
    out.mkdir(exist_ok=True)
    ratio = (y_train == 0).sum() / (y_train == 1).sum()
    models = {
     'logistic': LogisticRegression(class_weight='balanced',max_iter=1000,random_state=42),
     'tree': DecisionTreeClassifier(max_depth=6,class_weight='balanced',random_state=42),
     'forest': RandomForestClassifier(n_estimators=150,max_depth=12,class_weight='balanced',n_jobs=-1,random_state=42),
     'xgboost': XGBClassifier(n_estimators=150,max_depth=4,learning_rate=.05,scale_pos_weight=ratio,eval_metric='logloss',n_jobs=4,random_state=42)
    }
    results = []
    for name, model in models.items():
        steps = [('impute',SimpleImputer(strategy='median',add_indicator=True))]
        if name == 'logistic':
            steps.append(('scale',StandardScaler()))
        pipe = Pipeline(steps+[('model',model)])
        pipe.fit(X_train,y_train)
        p = pipe.predict_proba(X_val)[:,1]
        pred = p >= .5
        results.append(dict(model=name,AP=average_precision_score(y_val,p),ROC_AUC=roc_auc_score(y_val,p),precision=precision_score(y_val,pred,zero_division=0),recall=recall_score(y_val,pred,zero_division=0),F1=f1_score(y_val,pred,zero_division=0)))
        joblib.dump(pipe,out / f'{name}_baseline.joblib')
    scores = pd.DataFrame(results).sort_values('AP',ascending=False)
    scores.to_csv(out / 'baseline_scores.csv',index=False)
    return scores

def tune_models(root):
    train, val, features = load_training_data(root)
    target = 'failure_next_7_days'
    X_train, y_train = train[features], train[target].astype(int)
    X_val, y_val = val[features], val[target].astype(int)
    out = root / 'models'
    out.mkdir(exist_ok=True)
    from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
    times = np.array(sorted(train.timestamp.unique()))
    folds = []
    for a,b in TimeSeriesSplit(n_splits=3,gap=28).split(times):
        tr = np.flatnonzero(train.timestamp.isin(times[a]).to_numpy())
        va = np.flatnonzero(train.timestamp.isin(times[b]).to_numpy())
        assert y_train.iloc[tr].nunique()==2 and y_train.iloc[va].nunique()==2
        folds.append((tr,va))
    configs = {
     'forest': (RandomForestClassifier(class_weight='balanced',random_state=42,n_jobs=2),{'model__n_estimators':[100,150,250],'model__max_depth':[6,10,14,None],'model__min_samples_leaf':[2,5,10]}),
     'xgboost': (XGBClassifier(eval_metric='logloss',random_state=42,n_jobs=2),{'model__n_estimators':[100,150,250],'model__max_depth':[3,4,6],'model__learning_rate':[.03,.05,.1],'model__subsample':[.8,1.0],'model__scale_pos_weight':[1,5,10,20]})
    }
    candidates = {}
    for name,(est,params) in configs.items():
        pipe = Pipeline([('impute',SimpleImputer(strategy='median',add_indicator=True)),('model',est)])
        search = RandomizedSearchCV(pipe,params,n_iter=8,scoring='average_precision',cv=folds,n_jobs=2,random_state=42,error_score='raise')
        search.fit(X_train,y_train)
        candidates[name+'_tuned'] = search.best_estimator_
        print(name,search.best_score_,search.best_params_)
    for name in ['logistic','tree','forest','xgboost']:
        candidates[name+'_baseline'] = joblib.load(out / f'{name}_baseline.joblib')
    scores = {name:average_precision_score(y_val,m.predict_proba(X_val)[:,1]) for name,m in candidates.items()}
    print(pd.Series(scores).sort_values(ascending=False))
    winner = max(scores,key=scores.get)
    model = candidates[winner]
    from sklearn.metrics import precision_recall_curve
    p = model.predict_proba(X_val)[:,1]
    precision, recall, thresholds = precision_recall_curve(y_val,p)
    f2 = 5*precision[:-1]*recall[:-1]/np.maximum(4*precision[:-1]+recall[:-1],1e-12)
    threshold = float(thresholds[np.argmax(f2)])
    print('Selected model:',winner,'Threshold:',threshold,'Validation F2:',float(f2.max()))
    joblib.dump({'model':model,'features':features,'threshold':threshold,'name':winner},out/'selected_model.joblib')
    return winner, threshold, scores
