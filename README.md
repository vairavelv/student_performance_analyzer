# 📊 Student Performance Analyzer

A web-based data analysis application built with **Python, Pandas, NumPy, Plotly, and Streamlit**.
Upload or enter student marks and instantly get totals, averages, percentages, grades,
pass/fail status, rankings, and interactive charts.

## 🎯 Features

- Add students manually (editable table) or upload a CSV
- Automatic calculation of Total, Average, and Percentage
- Automatic Grade assignment (A+, A, B, C, D, E, F)
- Pass/Fail detection (fails if any subject < 35 marks)
- Class average, highest & lowest scorers
- Subject-wise average, top/bottom scorer per subject
- Interactive charts: bar, pie, histogram, radar comparison
- Filter students by status, grade, and percentage range
- Download analyzed results as CSV
- Ranking of students by total marks

## 🛠️ Technologies

- **Python** — core language
- **Pandas** — data processing
- **NumPy** — numerical calculations
- **Plotly** — interactive visualizations
- **Streamlit** — web UI
- **CSV** — data storage/import/export

## 📦 Project Structure

```
student_performance_analyzer/
├── app.py              # Main Streamlit application
├── sample_data.csv     # Example dataset (10 students, 5 subjects)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## 🚀 How to Run

1. **Install dependencies** (Python 3.9+ recommended):

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the app:**

   ```bash
   streamlit run app.py
   ```

3. Your browser will open automatically at `http://localhost:8501`.
   If it doesn't, open that URL manually.

## 📄 CSV Format

If you want to upload your own CSV, use this format — one `Name` column
plus one column per subject (marks out of 100):

```csv
Name,Math,Science,English,Social,Computer
Aarav Sharma,88,92,79,85,95
Priya Nair,45,50,60,55,48
...
```

A ready-to-use example is included: `sample_data.csv`.

## 🖱️ Using the App

1. Choose a data source from the sidebar: **Use sample data**, **Upload CSV**,
   or **Enter manually**.
2. If entering manually, set your subject names and number of students,
   fill in the editable table, then click **Analyze**.
3. Explore the four tabs:
   - **Student Table** — full results table + CSV download
   - **Charts** — bar chart of totals, grade pie chart, percentage histogram, pass/fail chart
   - **Subject-wise** — subject averages, top/bottom scorer per subject, radar comparison
   - **Highlights** — top scorer, lowest scorer, top 5 students, list of failing students
4. Use the sidebar filters to narrow down by **Status**, **Grade**, or **Percentage range**.

## ⚙️ Customization

- **Pass mark:** change `PASS_MARK` at the top of `app.py` (default: 35 out of 100 per subject).
- **Grading scale:** edit the `assign_grade()` function in `app.py` to match your institution's scale.
- **Default subjects:** edit `DEFAULT_SUBJECTS` in `app.py`.

## 📝 License

Free to use and modify for personal, academic, or educational purposes.
