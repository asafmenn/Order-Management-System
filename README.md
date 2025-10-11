# Order-Management-System
CI/CD using pytest on each pull request

Steps to run tests locally:
Pre-requisites:
1. All pre-defined packages should be installed, run: 
   'pip install -r requirements.txt' 
2. MongoDB server should be up, In terminal on the root of the project run: 
   'python run_server.py'.

FastAPI GUI:
http://127.0.0.1:8000/docs
Allows user to interact via the web with the DB.

Scenarios:
 - User can run a single test, or all the tests from the terminal using: 
   'pytest --html=report.html --self-contained-html'.
   This will generate logs artifacts and can be found under 'reports' directory with the corresponding date and time.
 - This repo triggers 2 actions upon pushing and creating a pull request (PR):
   1. Tests will automatically run on each PR to main/develop branches.
   2. Merging PR to main/develop branches will trigger also tagging to the repo if ALL the tests have passed.

