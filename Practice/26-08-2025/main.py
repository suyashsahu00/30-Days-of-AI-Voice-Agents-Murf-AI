# https://www.youtube.com/playlist?list=PLsvvBhdpMqBzWyrSOWg0PO67t2K7IaEhE


# Lessson 4
# from fastapi import FastAPI

# app= FastAPI()

# @app.get("/")
# async def root():
#     return {"message": "Hello World"}



#Lesson 5
# from fastapi import FastAPI

# app= FastAPI()

# # app= FastAPI(swagger_ui_parameters={"syntaxHighlight":False})
# app= FastAPI(swagger_ui_parameters={"syntaxHighlight.theme":"obsidian"})
# @app.get("/")
# async def root():
#     return {"message": "Hello World"}


# l-6 Path parameter
# from fastapi import FastAPI

# app= FastAPI()

# @app.get("/items/{item_id}")
# async def read_item(item_id :int):
#     return{"item_id": item_id}



#Query parameter

# from fastapi import FastAPI

# app= FastAPI()

# @app.get("/items/")
# async def read_item(item_id: int, q: str =None):
#     return{"item_id": item_id,"q":q}


# Path and Query Parameters Together:

# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/items/{item_id}")
# async def read_item(item_id: int, q: str = None):
#     return {"item_id": item_id, "q": q}






#L-7 Parameter Validation


# from fastapi import FastAPI

# from pydantic import BaseModel

# app= FastAPI()

# class Item(BaseModel):
#     name: str
#     # description: str = None
#     price: float
#     is_offer: bool =None


# @app.post("/items/")
# async def create_item(item: Item):
#     return item


# from fastapi import FastAPI, Query

# app = FastAPI()

# @app.get("/items/")
# async def read_items(q: str = Query(None, min_length=3, max_length=50)):
#     return {"q": q}




#8 Pydantic Schemas & Data Validation
# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI()

# # Pydantic model for the request body
# class Item(BaseModel):
#     name: str
#     description: str = None
#     price: float
#     tax: float = None

# # Route handler for handling POST requests to /items/
# @app.post("/items/")
# async def create_item(item: Item):
#     # Validation is automatically performed by Pydantic
#     print("Validated data:", item.model_dump())

#     return {"message": "Item created successfully","data":item.model_dump()}



#9 FastAPI - Accessing Form Data


# from fastapi import FastAPI, Form

# app = FastAPI()

# # Route handler for handling POST requests to /submit_form/
# @app.post("/submit_form/")
# async def submit_form(username: str = Form(...), password: str = Form(...)):
#     # Access the form data using the Form parameters
#     # FastAPI automatically parses and validates form data

#     # You can then use the form data as needed, such as validating credentials, saving to a database, etc.

#     # For demonstration purposes, let's just print the form data
#     print("Username:", username)
#     print("Password:", password)

#     # Return a response indicating success
#     return {"message": "Form submitted successfully", "username": username}



 #10 How to Upload File using FastAPI and save to Folder


# from fastapi import FastAPI, File, UploadFile
# from fastapi.responses import JSONResponse
# import os

# app = FastAPI()

# # Define the folder path where the uploaded files will be saved
# UPLOAD_FOLDER = "uploads"

# # Create the uploads folder if it doesn't exist
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# # Route handler for handling POST requests to /upload_file/
# @app.post("/upload_file/")
# async def upload_file(file: UploadFile = File(...)):
#     # Access the uploaded file using the UploadFile parameter

#     # You can then use the file as needed, such as saving it to disk, processing it, etc.

#     # Save the uploaded file to the uploads folder
#     file_path = os.path.join(UPLOAD_FOLDER, file.filename)
#     with open(file_path, "wb") as buffer:
#         buffer.write(await file.read())
    
#     # Return a response indicating success and the file details
#     return JSONResponse(content={
#         "message": "File uploaded successfully", 
#         "filename": file.filename,
#         "content_type": file.content_type
#     })




#11 FastAPI - Templates

# from fastapi import FastAPI, Request
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates

# app = FastAPI()

# # Initialize Jinja2 templates
# templates = Jinja2Templates(directory="templates")

# # Route handler for rendering the index page
# @app.get("/", response_class=HTMLResponse)
# async def index(request: Request):
#     return templates.TemplateResponse(
#         "index.html",
#         {"request": request, "title": "Welcome", "message": "Hello, FastAPI!"}
#     )




##12 How to serve static files in FastAPI

# from fastapi import FastAPI, Request
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates
# from fastapi.staticfiles import StaticFiles

# app = FastAPI()

# app.mount("/static", StaticFiles(directory="static"), name="static")

# # Initialize Jinja2 templates
# templates = Jinja2Templates(directory="templates")

# # Route handler for rendering the index page
# @app.get("/", response_class=HTMLResponse)
# async def index(request: Request):
#     return templates.TemplateResponse(
#         "index.html",
#         {"request": request, "title": "Welcome", "message": "Hello, FastAPI!"}
#     )





#13 FastAPI - HTML Form Templates


# from fastapi import FastAPI, Form, Request
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates

# app = FastAPI()

# # Initialize Jinja2 templates
# templates = Jinja2Templates(directory="templates")

# # Route handler for rendering the form
# @app.get("/", response_class=HTMLResponse)
# async def show_form(request: Request):
#     return templates.TemplateResponse("form.html", {"request": request})

# # Route handler for handling form submission
# @app.post("/submit_form/")
# async def submit_form(name: str = Form(...), email: str = Form(...)):
#     # Process form data as needed
#     return {"name": name, "email": email}





#14 FastAPI - Cookie Parameters


# from fastapi import FastAPI, Response, Request, Cookie

# app = FastAPI()

# # Route handler for setting cookies
# @app.get("/set_cookie/")
# async def set_cookie(response: Response):
#     # Set a cookie in the response
#     response.set_cookie(key="name", value="Suyash Sahu")
#     return {"message": "Cookie set successfully"}

# # Route handler for getting cookies
# @app.get("/get_cookie/")
# async def get_cookie(request: Request):
#     # Get a cookie from the request
#     cookie_value = request.cookies.get("name")
#     return {"cookie_value": cookie_value}







 #16 FastAPI - Nested Models

# from fastapi import FastAPI
# from typing import List
# from pydantic import BaseModel

# app = FastAPI()

# class Address(BaseModel):
#     street: str
#     city: str
#     zip_code: str

# class Person(BaseModel):
#     name: str
#     age: int
#     address: Address

# class Company(BaseModel):
#     name: str
#     employees: List[Person]

# @app.post("/company/", response_model=Company)
# async def create_company(company: Company):
#     return company






#17 FastAPI - Dependencies

from fastapi import FastAPI, Depends

app = FastAPI()

def get_db_connection():
    # Function to get database connection
    # Example implementation:
    return "Fake DB Connection"

def get_current_user():
    # Function to get current user
    # Example implementation:
    return "Fake User"

@app.get("/items/")
async def read_items(
    db: str = Depends(get_db_connection),
    current_user: str = Depends(get_current_user)
):
    return {"db_connection": db, "current_user": current_user}
