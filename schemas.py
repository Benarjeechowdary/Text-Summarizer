from pydantic import BaseModel,EmailStr,Field



class UserCreate(BaseModel):
    username:str = Field(min_length=1,max_length=50)
    email:EmailStr = Field(max_length=50)
    password:str = Field(min_length=1,max_length=50)


class UserResponse(BaseModel):
    username:str = Field(min_length=1,max_length=50)
    email:EmailStr = Field(max_length=50)


class LoginCreate(BaseModel):
    email:EmailStr = Field(max_length=50)
    password:str = Field(min_length=1,max_length=50)
