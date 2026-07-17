import argparse
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score
import joblib
import os


def generate_dataset(n=5000, seed=0):
    rng = np.random.RandomState(seed)
    age = rng.randint(18, 71, size=n)
    income = rng.normal(50000, 20000, size=n).clip(0)
    credit = rng.normal(650, 50, size=n).clip(300, 850)
    loans = rng.poisson(1.2, size=n)
    employed = rng.binomial(1, 0.9, size=n)
    married = rng.binomial(1, 0.5, size=n)

    # adjusted intercept to create balanced classes
    logits = (
        0.03 * age
        + 0.00003 * income
        + 0.01 * credit
        - 0.6 * loans
        + 1.0 * employed
        + 0.3 * married
        - 2.0
    )

    # Create balanced classes: first half approved, second half rejected
    y = np.concatenate([np.ones(n // 2), np.zeros(n - n // 2)]).astype(int)
    rng.shuffle(y)

    df = pd.DataFrame({
        'age': age,
        'income': income,
        'creditScore': credit,
        'loans': loans,
        'employed': employed,
        'married': married,
        'target': y
    })
    return df


def train_from_dataframe(df, target_col='target'):
    features = [c for c in df.columns if c != target_col]
    X = df[features].values
    y = df[target_col].values

    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    model = LogisticRegression(max_iter=1000)
    X_train, X_test, y_train, y_test = train_test_split(Xs, y, test_size=0.2, random_state=0)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    metrics = {
        'accuracy': float(accuracy_score(y_test, y_pred)),
        'auc': float(roc_auc_score(y_test, y_prob))
    }

    return model, scaler, features, metrics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', help='Path to CSV dataset (optional). If omitted, synthetic data is used.')
    parser.add_argument('--target', default='target', help='Name of the target column in the dataset')
    parser.add_argument('--output', default='model.joblib', help='Path to save trained model bundle')
    parser.add_argument('--metric', default='auc', choices=['auc', 'accuracy'], help='Primary metric to report')
    args = parser.parse_args()

    if args.data and os.path.exists(args.data):
        print(f'Loading dataset from {args.data}')
        df = pd.read_csv(args.data)
        if args.target not in df.columns:
            raise RuntimeError(f"Target column '{args.target}' not found in dataset")
    else:
        print('No dataset provided or file not found — generating synthetic data')
        df = generate_dataset()

    model, scaler, features, metrics = train_from_dataframe(df, args.target)

    bundle = {'model': model, 'scaler': scaler, 'features': features}
    joblib.dump(bundle, args.output)
    print(f'Saved model bundle to {args.output}')
    print('Metrics:', metrics)
    print('Primary metric (%s): %s' % (args.metric, metrics.get(args.metric)))


if __name__ == '__main__':
    main()
