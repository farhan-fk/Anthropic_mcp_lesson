import os
import json
from typing import Dict, Any
from pathlib import Path
from mcp.server.fastmcp import FastMCP
import anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("document_intelligence")

# Document storage directory
DOC_STORAGE = "documents_analyzed"
os.makedirs(DOC_STORAGE, exist_ok=True)


@mcp.tool()
def extract_text_from_file(file_path: str) -> str:
    """
    Extract text content from various document formats (TXT, PDF, etc.).
    
    Args:
        file_path: Path to the document file
        
    Returns:
        Extracted text content from the document
    """
    try:
        file_path = Path(file_path)
        
        if not file_path.exists():
            return f"Error: File not found at {file_path}"
        
        # Handle text files
        if file_path.suffix.lower() in ['.txt', '.md', '.log', '.csv']:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"Extracted {len(content)} characters from {file_path.name}\n\n{content}"
        
        # Handle PDF files
        elif file_path.suffix.lower() == '.pdf':
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page_num, page in enumerate(pdf_reader.pages):
                        text += f"\n--- Page {page_num + 1} ---\n"
                        text += page.extract_text()
                    return f"Extracted text from {len(pdf_reader.pages)} pages of {file_path.name}\n{text}"
            except ImportError:
                return "Error: PyPDF2 not installed. Install with: pip install PyPDF2"
        
        # Handle Word documents
        elif file_path.suffix.lower() in ['.docx', '.doc']:
            try:
                import docx
                doc = docx.Document(file_path)
                text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                return f"Extracted text from Word document {file_path.name}\n\n{text}"
            except ImportError:
                return "Error: python-docx not installed. Install with: pip install python-docx"
        
        else:
            return f"Error: Unsupported file format '{file_path.suffix}'. Supported formats: TXT, MD, PDF, DOCX"
    
    except Exception as e:
        return f"Error extracting text: {str(e)}"


@mcp.tool()
def analyze_document_with_ai(file_path: str, query: str = "Summarize this document") -> str:
    """
    Use Claude AI to analyze and extract intelligent insights from a document.
    
    Args:
        file_path: Path to the document file
        query: What you want to know about the document (default: summarize)
        
    Returns:
        AI-generated analysis of the document
    """
    try:
        # First extract the text
        text_content = extract_text_from_file(file_path)
        
        if text_content.startswith("Error"):
            return text_content
        
        # Initialize Anthropic client
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return "Error: ANTHROPIC_API_KEY not found in environment variables"
        
        client = anthropic.Anthropic(api_key=api_key)
        
        # Prepare the prompt
        prompt = f"""Here is the content of a document:

{text_content}

User request: {query}

Please provide a detailed response to the user's request about this document."""
        
        # Call Claude API
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        analysis = message.content[0].text
        
        # Save the analysis
        filename = Path(file_path).stem
        analysis_path = os.path.join(DOC_STORAGE, f"{filename}_analysis.json")
        
        analysis_data = {
            "document": str(file_path),
            "query": query,
            "analysis": analysis,
            "model": "claude-3-5-sonnet-20241022"
        }
        
        with open(analysis_path, 'w') as f:
            json.dump(analysis_data, f, indent=2)
        
        return f"Analysis saved to: {analysis_path}\n\n{analysis}"
    
    except Exception as e:
        return f"Error during AI analysis: {str(e)}"


@mcp.tool()
def get_document_metadata(file_path: str) -> str:
    """
    Extract metadata from a document file.
    
    Args:
        file_path: Path to the document file
        
    Returns:
        JSON string with document metadata
    """
    try:
        file_path = Path(file_path)
        
        if not file_path.exists():
            return f"Error: File not found at {file_path}"
        
        metadata = {
            "filename": file_path.name,
            "extension": file_path.suffix,
            "size_bytes": file_path.stat().st_size,
            "size_kb": round(file_path.stat().st_size / 1024, 2),
            "last_modified": str(file_path.stat().st_mtime),
            "absolute_path": str(file_path.absolute())
        }
        
        # PDF-specific metadata
        if file_path.suffix.lower() == '.pdf':
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    metadata["page_count"] = len(pdf_reader.pages)
                    if pdf_reader.metadata:
                        metadata["pdf_info"] = {
                            "title": pdf_reader.metadata.get('/Title', 'N/A'),
                            "author": pdf_reader.metadata.get('/Author', 'N/A'),
                            "subject": pdf_reader.metadata.get('/Subject', 'N/A'),
                            "creator": pdf_reader.metadata.get('/Creator', 'N/A')
                        }
            except ImportError:
                metadata["note"] = "Install PyPDF2 for detailed PDF metadata"
        
        return json.dumps(metadata, indent=2)
    
    except Exception as e:
        return f"Error getting metadata: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
