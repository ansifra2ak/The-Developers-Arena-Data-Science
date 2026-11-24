from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, StrictInt, StrictFloat
from src.model_inference import predict,metadata
import logging
app=FastAPI(title='Real Estate Intelligence API',version='1.0')
class Property(BaseModel):
    model_config=ConfigDict(extra='forbid')
    Area: StrictInt|StrictFloat
    Bedrooms: StrictInt
    Bathrooms: StrictInt
    Age: StrictInt
    Location: str
    Property_Type: str
@app.get('/health')
def health():
    try: return {'status':'ok','model_version':metadata()['version']}
    except OSError: raise HTTPException(503,'Model unavailable')
@app.get('/model')
def model():
    try: return metadata()
    except OSError: raise HTTPException(503,'Model unavailable')
@app.post('/predict')
def prediction(property:Property):
    try: return {'predicted_price':predict(property.model_dump()),'units':'Unspecified source price units','version':metadata()['version']}
    except ValueError as e: raise HTTPException(422,str(e))
    except Exception:
        logging.exception('Inference failed');raise HTTPException(503,'Prediction unavailable')
