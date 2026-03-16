from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect("employees.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create table if not exists
def init_db():
    conn = get_db()
    conn.execute('''
    CREATE TABLE IF NOT EXISTS employees(
        emp_id TEXT PRIMARY KEY,
        name TEXT,
        designation TEXT,
        basic_salary REAL,
        hra REAL,
        da REAL,
        allowance REAL,
        pf REAL,
        esi REAL
    )
    ''')
    conn.commit()
    conn.close()


@app.route('/')
def home():
    conn = get_db()
    employees = conn.execute("SELECT * FROM employees").fetchall()
    conn.close()

    return render_template("index.html", employees=employees)


@app.route('/add', methods=['POST'])
def add_employee():

    emp_id = request.form['emp_id']
    name = request.form['name']
    designation = request.form['designation']
    salary = request.form['salary']
    hra = request.form['hra']
    da = request.form['da']
    allowance = request.form['allowance']
    pf = request.form['pf']
    esi = request.form['esi']

    conn = get_db()

    conn.execute('''
    INSERT INTO employees
    VALUES (?,?,?,?,?,?,?,?,?)
    ''', (emp_id, name, designation, salary, hra, da, allowance, pf, esi))

    conn.commit()
    conn.close()

    return home()


@app.route('/payslip', methods=['POST'])
def generate_payslip():

    emp_id = request.form['emp_id']
    leaves = int(request.form['leaves'])

    conn = get_db()

    emp = conn.execute(
        "SELECT * FROM employees WHERE emp_id=?",
        (emp_id,)
    ).fetchone()

    conn.close()

    if emp:

        basic = float(emp["basic_salary"])

        hra_amt = basic * float(emp["hra"]) / 100
        da_amt = basic * float(emp["da"]) / 100
        allow_amt = basic * float(emp["allowance"]) / 100

        gross = basic + hra_amt + da_amt + allow_amt

        pf_ded = basic * float(emp["pf"]) / 100
        esi_ded = gross * float(emp["esi"]) / 100

        daily_salary = basic / 30
        leave_deduction = daily_salary * leaves

        net = gross - (pf_ded + esi_ded + leave_deduction)

        return render_template(
            "payslip.html",
            emp=emp,
            hra=hra_amt,
            da=da_amt,
            allow=allow_amt,
            pf=pf_ded,
            esi=esi_ded,
            leave_deduction=leave_deduction,
            gross=gross,
            net=net
        )

    return "Employee not found"


if __name__ == "__main__":
    init_db()
    app.run(debug=True)