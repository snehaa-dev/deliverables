# Local LLM Integration Setup Guide

## Prerequisites

1. **Install Ollama**
```bash
# Linux/macOS
curl -fsSL https://ollama.ai/install.sh | sh

# Or download from: https://ollama.ai/download
```

2. **Install Dependencies**
```bash
# Backend
cd backend
pip install -r requirements.txt

# CLI
cd ../cli
pip install -r requirements.txt
```

## Setup Steps

### 1. Start Ollama Service
```bash
ollama serve
```

### 2. Pull Required Models
```bash
# Text generation model (choose one)
ollama pull llama2          # 7B model (~4GB)
ollama pull mistral         # 7B model (~4GB)
ollama pull codellama       # 7B model (~4GB)

# Vision model for image analysis
ollama pull llava           # Vision model (~4GB)
```

### 3. Start Backend API
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Test AI Integration
```bash
cd cli
python cli.py ai --help
```

## Usage Examples

### 1. Generate AI Content
```bash
# Basic content generation
python cli.py ai generate --user-id john --prompt "launching new mobile app"

# With specific tone
python cli.py ai generate --user-id john --prompt "team milestone celebration" --tone "excited"

# Dry run (generate without posting)
python cli.py ai generate --user-id john --prompt "product update" --dry-run
```

### 2. AI-Powered Image Posts
```bash
# Analyze image and generate content
python cli.py ai image-post --user-id john --image pictures/f3.png --context "dashboard showcase"

# With additional context
python cli.py ai image-post --user-id john --image pictures/f1.png --context "new feature launch" --platforms "twitter"
```

### 3. Improve Existing Content
```bash
# Make content more engaging
python cli.py ai improve --content "We launched a new feature" --improvement "more exciting"

# Make it more professional
python cli.py ai improve --content "Check this out!" --improvement "more professional"
```

### 4. Generate Hashtags
```bash
# Generate hashtags for Twitter
python cli.py ai hashtags --content "Our new analytics dashboard is amazing" --platform "twitter"

# Generate more hashtags
python cli.py ai hashtags --content "Team celebration post" --count 8
```

## Example Outputs

### Content Generation Example
```bash
$ python cli.py ai generate --user-id john --prompt "new AI feature launch" --tone "excited"

🤖 Generating content with AI...
Prompt: new AI feature launch
Tone: excited
Platforms: twitter,linkedin

📝 Generated Content:
==================================================

🐦 Twitter:
   🚀 BIG NEWS! Our AI-powered feature is LIVE! 
   Experience the future of automation today ⚡
   #AI #Innovation #TechLaunch #Automation
   Characters: 156/280

💼 LinkedIn:
   We're thrilled to announce the launch of our groundbreaking AI feature! 
   
   This innovation represents months of research and development, designed to 
   revolutionize how teams work with data and automation.
   
   Key benefits:
   • Intelligent automation
   • Real-time insights  
   • Seamless integration
   
   Ready to experience the future? 
   
   #ArtificialIntelligence #Innovation #ProductLaunch #Technology

Do you want to post this content? [y/N]: 
```

### Image Analysis Example
```bash
$ python cli.py ai image-post --user-id john --image pictures/f3.png --context "dashboard showcase"

🖼️  Analyzing image: pictures/f3.png
📝 Context: dashboard showcase

🔍 Image Analysis:
==================================================
Description: The image shows a modern analytics dashboard with multiple data visualizations including bar charts, line graphs, and key performance indicators. The interface features a dark theme with clean, professional styling and intuitive data organization.

📝 Generated Content:
==================================================

🐦 Twitter:
   📊 Our analytics dashboard brings clarity to complex data! 
   Clean design meets powerful insights 💡
   #Analytics #Dashboard #DataViz #UI

💼 LinkedIn:
   Excited to showcase our latest analytics dashboard! 
   
   This interface represents our commitment to making data accessible and actionable. 
   Every element is designed for clarity and efficiency.
   
   Features highlighted:
   • Intuitive data visualization
   • Real-time performance metrics
   • Clean, professional interface
   • Responsive design
   
   #BusinessIntelligence #DataAnalytics #UserExperience #ProductDesign
```

## API Endpoints

The integration adds these new endpoints:

- `POST /ai/generate-content` - Generate social media content
- `POST /ai/analyze-image` - Analyze images and generate content  
- `POST /ai/improve-content` - Improve existing content
- `POST /ai/generate-hashtags` - Generate relevant hashtags
- `GET /ai/models` - List available models
- `POST /ai/switch-model` - Switch LLM model
- `GET /ai/health` - Check AI service health

## Troubleshooting

### Common Issues

1. **"Model not found" error**
```bash
# Pull the required model
ollama pull llama2
```

2. **"Connection refused" error**
```bash
# Make sure Ollama is running
ollama serve
```

3. **Slow performance**
```bash
# Use smaller model
ollama pull llama2:7b-chat-q4_0  # Quantized version
```

4. **Out of memory**
```bash
# Use smaller model or increase system RAM
ollama pull tinyllama  # 1B model (~600MB)
```

### Performance Tips

- **GPU Acceleration**: Ollama automatically uses GPU if available
- **Model Selection**: Start with `llama2` for best balance of quality/speed
- **Memory Management**: Models stay loaded in memory for faster subsequent calls
- **Batch Processing**: Generate multiple posts at once for efficiency

## Model Recommendations

| Use Case | Model | Size | Quality | Speed |
|----------|-------|------|---------|-------|
| General content | `llama2` | 4GB | High | Medium |
| Code/technical | `codellama` | 4GB | High | Medium |
| Fast responses | `tinyllama` | 600MB | Medium | Fast |
| Best quality | `mistral` | 4GB | Very High | Medium |
| Image analysis | `llava` | 4GB | High | Slow |

## Security Notes

- All processing happens locally - no data sent to external APIs
- Models are downloaded once and cached locally
- No API keys required for local LLM functionality
- Full offline capability once models are downloaded
