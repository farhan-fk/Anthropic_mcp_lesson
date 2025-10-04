# 🔒 Security Guidelines for MCP Project

## 🚨 API Key Security Assessment

### ✅ Current Security Status: GOOD
Your project correctly implements API key security:

- **No hardcoded API keys** found in source code
- **Proper environment variable usage** with `Anthropic()` constructor
- **dotenv implementation** for local development

### 🔍 Files Checked
- ✅ `mcp_many_server_chatbot.py` - Uses `Anthropic()` (secure)
- ✅ `mcp_chatbot.py` - Uses `Anthropic()` (secure)
- ✅ `mcp_server_tool_creation.py` - No API usage
- ✅ `remote_research_server.py` - No direct API usage
- ✅ `server_config.json` - No secrets exposed

## 🛡️ Security Best Practices

### API Key Management

#### ✅ DO:
```python
# Correct way - reads from environment
from anthropic import Anthropic
client = Anthropic()  # Reads ANTHROPIC_API_KEY automatically
```

#### ❌ DON'T:
```python
# Never do this!
client = Anthropic(api_key="sk-ant-api03-...")  # EXPOSED!
```

### Environment Variables Setup

#### 1. Create `.env` file (already gitignored):
```env
ANTHROPIC_API_KEY=your_actual_key_here
OPENAI_API_KEY=your_openai_key_here
# Add other sensitive variables
```

#### 2. Load in your code:
```python
from dotenv import load_dotenv
load_dotenv()
# Now environment variables are available
```

### Git Security

#### Your `.gitignore` already includes:
```gitignore
# Environment files
.env
.venv
env/
venv/

# API keys and secrets
*.key
*secret*
*SECRET*
*token*
*TOKEN*
*password*
*PASSWORD*
```

## 🌐 Network Security for Remote Servers

### Local Network Access
```python
# Your current setup - secure for local development
mcp = FastMCP("server", host="0.0.0.0", port=8001)
```

**Security Notes:**
- `0.0.0.0` exposes server to local network only
- Port 8001 is not exposed to internet by default
- Use firewall rules for additional protection

### Production Deployment Considerations

#### For Internet Deployment:
```python
# Add authentication and HTTPS
mcp = FastMCP(
    "server", 
    host="127.0.0.1",  # Localhost only
    port=8001,
    # Add SSL/TLS configuration
    # Add authentication middleware
)
```

## 🔐 MCP Server Security

### File Access Protection
```python
import os
from pathlib import Path

@mcp.tool()
def safe_read_file(file_path: str) -> str:
    """Safely read files with path validation"""
    # Validate path is within allowed directory
    allowed_base = Path("./papers")
    requested_path = Path(file_path).resolve()
    
    if not str(requested_path).startswith(str(allowed_base.resolve())):
        return "Error: Access denied to path outside allowed directory"
    
    try:
        return requested_path.read_text()
    except Exception as e:
        return f"Error reading file: {str(e)}"
```

### Input Validation
```python
@mcp.tool()
def search_papers(topic: str, max_results: int = 5) -> List[str]:
    """Search with input validation"""
    # Validate inputs
    if not topic.strip():
        return "Error: Topic cannot be empty"
    
    if max_results < 1 or max_results > 20:
        return "Error: max_results must be between 1 and 20"
    
    # Sanitize topic for safety
    safe_topic = topic.replace('"', '').replace("'", "")
    
    # Proceed with search...
```

## 🚦 Rate Limiting and Usage

### API Rate Limiting
```python
import time
from functools import wraps

def rate_limit(calls_per_minute=10):
    def decorator(func):
        last_called = [0.0]
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            if now - last_called[0] < 60 / calls_per_minute:
                return "Error: Rate limit exceeded"
            last_called[0] = now
            return func(*args, **kwargs)
        return wrapper
    return decorator

@mcp.tool()
@rate_limit(calls_per_minute=5)
def limited_search(topic: str) -> str:
    """Rate-limited search function"""
    pass
```

## 🔍 Monitoring and Logging

### Security Logging
```python
import logging

# Set up security logging
security_logger = logging.getLogger('security')
security_logger.setLevel(logging.INFO)

@mcp.tool()
def monitored_function(param: str) -> str:
    """Function with security monitoring"""
    # Log access attempts
    security_logger.info(f"Tool accessed: {param[:50]}...")
    
    try:
        result = process_request(param)
        security_logger.info("Tool execution successful")
        return result
    except Exception as e:
        security_logger.error(f"Tool execution failed: {str(e)}")
        return "Error occurred during processing"
```

## 🚨 Pre-Commit Security Checklist

Before pushing to GitHub:

### ✅ Code Review Checklist:
- [ ] No API keys in source code
- [ ] Environment variables used properly
- [ ] `.env` file in `.gitignore`
- [ ] Input validation implemented
- [ ] File path restrictions in place
- [ ] Error messages don't leak sensitive info
- [ ] Rate limiting considered
- [ ] Logging configured appropriately

### 🔍 Quick Security Scan:
```bash
# Search for potential secrets (run in your MCP directory)
grep -r "api.key\|API_KEY\|sk-" --exclude-dir=venv .
grep -r "password\|secret\|token" --exclude-dir=venv .
```

## 🛠️ Security Tools and Validation

### Environment Validation Script
```python
# security_check.py
import os
from dotenv import load_dotenv

def validate_environment():
    """Validate security setup"""
    load_dotenv()
    
    required_vars = ['ANTHROPIC_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {missing_vars}")
        return False
    
    print("✅ All required environment variables are set")
    return True

if __name__ == "__main__":
    validate_environment()
```

## 📋 Production Security Recommendations

### For Production Deployment:

1. **Use HTTPS only**
2. **Implement authentication** (API keys, OAuth)
3. **Add request logging** and monitoring
4. **Use container security** if deploying with Docker
5. **Regular security audits** of dependencies
6. **Implement CORS policies** for web access
7. **Use secrets management** services (AWS Secrets, Azure Key Vault)

### Example Production Configuration:
```python
# production_server.py
from mcp.server.fastmcp import FastMCP
import ssl

mcp = FastMCP(
    "production_server",
    host="127.0.0.1",  # Localhost only
    port=8001,
    # SSL configuration
    ssl_context=ssl.create_default_context(ssl.Purpose.CLIENT_AUTH),
    # Authentication middleware
    middleware=[auth_middleware, logging_middleware]
)
```

## 🎓 Security Learning Resources

- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [Python Security Best Practices](https://python.org/dev/security/)
- [Anthropic API Security Guide](https://docs.anthropic.com/en/api/security)

---

## 📞 Security Contact

If you discover a security vulnerability in this project:
1. **Do not** create a public issue
2. Review the code carefully before deployment
3. Test in a secure environment first

**Remember: This is a learning project. Always follow your organization's security policies in production environments.**