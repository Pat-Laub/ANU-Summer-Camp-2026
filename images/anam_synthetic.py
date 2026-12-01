from pathlib import Path
from actuarialnam import ANAM
from actuarialnam.utils import generate_synthetic_data

df = generate_synthetic_data(n_samples=50_000, noise_level=1.0, random_state=1)
train, val = df.iloc[:40_000], df.iloc[40_000:]
model = ANAM(
    distribution="gamma",
    features=["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8"],
    interactions=[("X3", "X4"), ("X5", "X6"), ("X7", "X8")],
    smoothness=1e-3,
)
model.fit(train.drop(columns="Y"), train["Y"], X_val=val.drop(columns="Y"), y_val=val["Y"],
          epochs=300, batch_size=5000, lr=0.01, patience=40, random_state=1)
model.save(Path("models/anam_synthetic.pt"))
