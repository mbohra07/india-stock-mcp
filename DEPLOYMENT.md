# Deployment Guide: India Stock Exchange MCP HTTP Server

## Prerequisites

1. Your India Stock Exchange MCP server code
2. Railway/Render/Fly.io account (free tier works)
3. Git repository

## Step 1: Prepare Your Repository

Create a deployment folder with these files:

```
deployment/
├── Dockerfile
├── requirements-deploy.txt
├── mcp_http_wrapper_deploy.py
├── railway.toml
├── .dockerignore
└── Indian-Stock-Exchange-MCP/  (copy your MCP server here)
```

**Copy your India Stock Exchange MCP server:**
```bash
cp -r /Users/madhurambohra/Desktop/trading_assistant/Indian-Stock-Exchange-MCP ./deployment/
```

## Step 2: Deploy to Railway (Recommended)

### Option A: Using Railway CLI

1. **Install Railway CLI:**
   ```bash
   npm install -g @railway/cli
   ```

2. **Login:**
   ```bash
   railway login
   ```

3. **Initialize project:**
   ```bash
   cd deployment
   railway init
   ```

4. **Deploy:**
   ```bash
   railway up
   ```

5. **Get your URL:**
   ```bash
   railway domain
   ```

### Option B: Using Railway Dashboard

1. Go to [railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub repo"
3. Connect your GitHub account
4. Select your repository
5. Railway will auto-detect the Dockerfile and deploy
6. Once deployed, go to "Settings" → "Networking" → "Generate Domain"
7. Your MCP server will be available at: `https://your-project.railway.app/mcp`

## Step 3: Deploy to Render (Alternative)

1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name:** india-stock-mcp
   - **Environment:** Docker
   - **Instance Type:** Free
5. Click "Create Web Service"
6. Your URL: `https://india-stock-mcp.onrender.com/mcp`

## Step 4: Deploy to Fly.io (Alternative)

1. **Install Fly CLI:**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login:**
   ```bash
   fly auth login
   ```

3. **Launch:**
   ```bash
   cd deployment
   fly launch
   ```

4. **Deploy:**
   ```bash
   fly deploy
   ```

5. **Your URL:** `https://your-app.fly.dev/mcp`

## Step 5: Test Your Deployment

Update your client code to use the public URL:

```python
# Before (local)
async with streamablehttp_client("http://localhost:8000/mcp") as (read, write, _):

# After (deployed)
async with streamablehttp_client("https://your-project.railway.app/mcp") as (read, write, _):
```

Test it:
```bash
curl https://your-project.railway.app/health
```

Should return:
```json
{
  "status": "healthy",
  "service": "India Stock Exchange MCP HTTP Server"
}
```

## Step 6: Update Your Streamlit App

Create a new file `india_stock_agent_cloud.py`:

```python
import os
import asyncio
import streamlit as st
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_groq import ChatGroq
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession
from langgraph.prebuilt import create_react_agent

os.environ["GROQ_API_KEY"] = "your-groq-key"

model = ChatGroq(model='llama-3.3-70b-versatile', temperature=0)

# Use your deployed URL
MCP_SERVER_URL = "https://your-project.railway.app/mcp"

async def answer_question_async(query):
    async with streamablehttp_client(MCP_SERVER_URL) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)
            agent = create_react_agent(model, tools)
            response = await agent.ainvoke({
                "messages": [{"role": "user", "content": query}]
            })
            return response["messages"][-1].content

# ... rest of your Streamlit code
```

## Troubleshooting

### Build fails
- Check that `Indian-Stock-Exchange-MCP` folder is in the deployment directory
- Verify `build/index.js` exists in the MCP server folder

### Server starts but crashes
- Check logs: `railway logs` or in Railway dashboard
- Verify Node.js version compatibility

### Can't connect to MCP endpoint
- Test health endpoint: `curl https://your-url/health`
- Check CORS settings if accessing from browser
- Verify the `/mcp` endpoint is accessible

## Cost Estimates

- **Railway:** Free tier includes 500 hours/month (enough for testing)
- **Render:** Free tier with auto-sleep after 15 min inactivity
- **Fly.io:** Free tier includes 3 shared VMs

## Next Steps

1. Add authentication to your MCP endpoint
2. Set up monitoring and logging
3. Configure custom domain
4. Add rate limiting
5. Set up CI/CD for automatic deployments

## Support

If you encounter issues:
1. Check deployment logs
2. Verify all files are in the correct location
3. Test locally with Docker first: `docker build -t mcp-server . && docker run -p 8000:8000 mcp-server`
