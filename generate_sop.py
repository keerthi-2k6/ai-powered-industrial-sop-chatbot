import os

# Folder for SOPs
folder = "sop_docs"
os.makedirs(folder, exist_ok=True)

# Sample SOPs data
sops = {
    "leave_application": """Leave Application Process
Purpose: To standardize leave requests
Scope: All employees
Procedure:
1. Employee submits form
2. Manager approves
3. HR updates balance
Records:
- Leave requests
- Approval logs
""",
    "recruitment_process": """Recruitment Process
Purpose: To hire qualified candidates efficiently
Scope: All open positions
Procedure:
1. HR posts job opening
2. Candidates apply
3. Manager screens resumes
4. Interviews conducted
5. Selection and offer
Records:
- Job postings
- Candidate evaluation logs
""",
    "employee_exit": """Employee Exit Process
Purpose: To manage employee separation professionally
Scope: All voluntary resignations, retirements, terminations
Procedure:
1. Employee submits resignation
2. Manager approves
3. HR completes exit formalities
Records:
- Resignation form
- Exit clearance
""",
    "training_process": """Training Process
Purpose: To upskill employees
Scope: All employees
Procedure:
1. Identify training needs
2. Schedule sessions
3. Conduct training
4. Track progress
Records:
- Attendance logs
- Feedback forms
""",
    "expense_claim": """Expense Claim Process
Purpose: To reimburse employee expenses
Scope: All employees
Procedure:
1. Submit claim with receipts
2. Manager verifies
3. Finance approves and reimburses
Records:
- Expense claim forms
- Approval logs
""",
    "performance_review": """Performance Review Process
Purpose: To evaluate employee performance
Scope: All employees
Procedure:
1. Manager sets goals
2. Mid-year review
3. Year-end review
4. Feedback discussion
Records:
- Review forms
- Feedback notes
""",
    "it_access_request": """IT Access Request
Purpose: To manage system access
Scope: All employees
Procedure:
1. Submit access request
2. IT approves
3. Credentials provided
Records:
- Request logs
- Access logs
""",
    "purchase_request": """Purchase Request Process
Purpose: To standardize procurement
Scope: All departments
Procedure:
1. Submit purchase request
2. Manager approves
3. Finance processes order
Records:
- Request forms
- Approval logs
""",
    "asset_allocation": """Asset Allocation Process
Purpose: To assign company assets
Scope: All employees
Procedure:
1. Submit asset request
2. IT/Admin approves
3. Asset handed over
Records:
- Asset logs
- Allocation forms
""",
    "onboarding_process": """Employee Onboarding
Purpose: To integrate new hires efficiently
Scope: All new employees
Procedure:
1. HR completes joining formalities
2. IT sets up accounts
3. Orientation conducted
Records:
- Onboarding checklist
- Employee forms
""",
    "travel_request": """Travel Request Process
Purpose: To standardize official travel
Scope: All employees
Procedure:
1. Submit travel request
2. Manager approves
3. HR/Travel desk arranges booking
Records:
- Travel request forms
- Approval logs
""",
    "health_safety": """Health and Safety Guidelines
Purpose: To ensure workplace safety
Scope: All employees
Procedure:
1. Follow safety protocols
2. Report incidents
3. Conduct regular training
Records:
- Incident logs
- Training attendance
""",
    "confidentiality_policy": """Confidentiality Policy
Purpose: To protect company information
Scope: All employees
Procedure:
1. Sign NDA
2. Follow data handling protocols
3. Report breaches
Records:
- NDA forms
- Breach reports
""",
    "code_of_conduct": """Code of Conduct
Purpose: To maintain workplace ethics
Scope: All employees
Procedure:
1. Follow company policies
2. Respect colleagues
3. Report violations
Records:
- Policy acknowledgments
- Incident reports
""",
    "grievance_redressal": """Grievance Redressal
Purpose: To address employee complaints
Scope: All employees
Procedure:
1. Submit grievance
2. HR investigates
3. Resolution communicated
Records:
- Grievance forms
- Resolution logs
""",
    "promotion_process": """Promotion Process
Purpose: To manage career advancement
Scope: Eligible employees
Procedure:
1. Manager evaluates performance
2. HR verifies eligibility
3. Promotion approved
Records:
- Evaluation forms
- Promotion letters
""",
    "work_from_home": """Work From Home Policy
Purpose: To manage remote work
Scope: All employees eligible
Procedure:
1. Submit WFH request
2. Manager approves
3. Track attendance
Records:
- WFH requests
- Attendance logs
""",
    "asset_return": """Asset Return Process
Purpose: To manage return of company assets
Scope: Exiting employees
Procedure:
1. Submit asset return form
2. IT/Admin verifies
3. Clearances completed
Records:
- Return forms
- Verification logs
""",
    "salary_disbursement": """Salary Disbursement Process
Purpose: To ensure timely salary payment
Scope: All employees
Procedure:
1. HR finalizes payroll
2. Finance processes payment
3. Salary credited to account
Records:
- Payroll sheets
- Bank confirmations
""",
}

# Create files automatically
for name, content in sops.items():
    filepath = os.path.join(folder, f"{name}.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

print(f"Created {len(sops)} SOP files in '{folder}' folder.")
