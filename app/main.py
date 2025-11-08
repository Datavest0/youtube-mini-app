from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pprint import pprint
from fastapi.staticfiles import StaticFiles
import requests
from numerize.numerize import numerize as numerize_func  # avoid name conflict

CHANNELS = {
    'qazi': 'UCqrILQNl5Ed9Dz6CGMyvMTQ',
    'mrbeast': 'UCX60Q3DkcsbYNE6H8uQQuVA',
    'mkbhd': 'UCBJycsmduvYEL83R_U4JriQ',
    'pm': 'UC3DkFux8Iv-aYnTRWzwaiBA'
    }

ACTIVE_CHANNEL = CHANNELS['mrbeast']

app = FastAPI()

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

# Register custom Jinja filter manually
def numerize_filter(views):
    return numerize_func(views, 1) 

def quality_image(thumbnails):
    return thumbnails[3]['url'] if len(thumbnails) >= 4 else thumbnails[0]['url']

# Register it to the Jinja2 environment
templates.env.filters["numerize"] = numerize_filter  # ✅ Jinja2 custom filter
templates.env.filters["quality_image"] = quality_image  # ✅ Jinja2 custom filter


# Mount static directory
app.mount("/static", StaticFiles(directory="static"), name="static")


mock_data = {
    'contents': [
        {
            'type': 'video', 
            'video': {
                'islivenow': False,
                'publishedTimeText': None,
                'stats': {'views': 23000},
                'title': '🔴 Build Medium App with Next.Js and FIrebase',
                'thumbnails': [
                    {'url': 'link.com'}, 
                    {'url': 'link.com'},
                    ]  
            }
        },
        {
            'type': 'video', 
            'video': {
                'islivenow': False,
                'publishedTimeText': '10 days ago',
                'stats': {'views': 44333},
                'title': '🔴 Build Modern Portfolio with NextJS, TypeScript, SSR, and CMS',
                'thumbnails': [
                    {'url': 'link.com'}, 
                    {'url': 'link.com'},
                    ]  
            }
        }
    ],
    
    'cursorNext': 'blah'
    }

# first_video = data['contents'][0]['video']

# pprint(first_video)
# pprint(first_video['title'])
# pprint(first_video['publishedTimeText'])
# pprint(first_video['thumbnails'])

@app.get('/', response_class=HTMLResponse)
def home(request: Request):
    url = "https://youtube138.p.rapidapi.com/channel/videos/"
    querystring = {
    "id": ACTIVE_CHANNEL,
    "hl":"en","gl":"US"
    }
    headers = {
        "x-rapidapi-key":"031f8c7f35mshb1dfe56f70d07d2p1a7355jsn83235c7f4b2f",
        "x-rapidapi-host": "youtube138.p.rapidapi.com"
        }
    
    try:
        response = requests.get(url, headers=headers, params=querystring)
        response.raise_for_status()

        data = response.json()
        contents = data['contents']
        videos = [video['video'] for video in contents if video['video'].get('publishedTimeText')]

        # Fallback to mock data if API returns no usable videos
        if not videos:
            contents = mock_data['contents']
            videos = [video['video'] for video in contents if video['video'].get('publishedTimeText')]

        # Safely pick the first video or None
        video = videos[0] if videos else None

        return templates.TemplateResponse("video.html", {"request": request, "videos": videos, "video": video})
    
    except requests.RequestException as e:
        # Return mock data along with error message if API fails
        return JSONResponse(content={"error": str(e), "data": mock_data}, status_code=500)
   

@app.get('/mock', response_class=JSONResponse)
def get_mock():
    """
    Endpoint: /mock
    Description: Returns predefined static mock data for development/testing.
    """
    return JSONResponse(content=mock_data)