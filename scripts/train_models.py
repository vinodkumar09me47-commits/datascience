from pathlib import Path
from ml.train import train_baselines, tune_models

def main():
    root = Path(__file__).resolve().parents[1]
    print(train_baselines(root))
    print(tune_models(root))

if __name__ == '__main__':
    main()
