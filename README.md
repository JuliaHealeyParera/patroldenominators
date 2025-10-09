# 🗺️ Police Patrol Demographics

This project analyzes geospatial and census data to estimate demographic characteristics within police patrol districts — currently focused on **North Carolina**, with plans to expand to more cities and integrate into a web application.

The original implementation was in **R**, and this version converts the workflow to **Python** for easier scalability and integration.


## ⚙️ Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/patroldenominators.git

cd patroldenominators
```

### 2. Create the virtual environment
```bash
python -m venv .venv
```

### 3. Activate the virtual environment 
```bash
# Windows (PowerShell)
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 4. Install the dependencies
```bash
pip install -r requirements.txt
```


## 🧠 Dependencies

Core Python libraries used:

- geopandas – spatial data handling

- pandas – data manipulation

- numpy – numerical operations

- shapely – geometry objects

- matplotlib – plotting and visualization


## 🚀 Future Work

- Expand to additional cities beyond NC

- Integrate live Census data APIs

- Develop a web app interface (Flask or FastAPI)

- Automate shapefile ingestion and preprocessing
