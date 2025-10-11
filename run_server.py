import uvicorn

if __name__ == "__main__":    # Name of this current file (used to invoke the DB and FastAPI)
    uvicorn.run("mongo:app", host="127.0.0.1", port=8000, reload=True, log_level="debug")
