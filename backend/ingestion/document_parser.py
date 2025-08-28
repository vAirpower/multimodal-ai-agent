"""
Document Parser Module

Provides unified document parsing for various file formats including:
- PDF files
- Word documents (.docx)
- PowerPoint presentations (.pptx)
- Text files (.txt, .md, .json, .yaml, .csv)
- HTML files
"""

import os
import json
import yaml
import csv
import mimetypes
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

# Document parsing libraries
import PyPDF2
from pdfplumber import PDF
from docx import Document as WordDocument
from pptx import Presentation
from bs4 import BeautifulSoup
import markdown
import chardet

# For image extraction from documents
from PIL import Image
import io
import base64


class DocumentType(Enum):
    """Supported document types."""
    PDF = "pdf"
    WORD = "word"
    POWERPOINT = "powerpoint"
    TEXT = "text"
    MARKDOWN = "markdown"
    HTML = "html"
    JSON = "json"
    YAML = "yaml"
    CSV = "csv"
    IMAGE = "image"
    UNKNOWN = "unknown"


@dataclass
class DocumentMetadata:
    """Metadata for parsed documents."""
    file_path: str
    file_name: str
    file_size: int  # in bytes
    document_type: DocumentType
    mime_type: Optional[str] = None
    created_at: Optional[datetime] = None
    modified_at: Optional[datetime] = None
    author: Optional[str] = None
    title: Optional[str] = None
    subject: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    language: Optional[str] = None
    encoding: Optional[str] = None
    custom_metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DocumentChunk:
    """Represents a chunk of document content."""
    content: str
    chunk_index: int
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    chunk_type: str = "text"  # text, table, image, code, etc.
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None


@dataclass
class ParsedDocument:
    """Container for parsed document data."""
    metadata: DocumentMetadata
    content: str  # Full text content
    chunks: List[DocumentChunk] = field(default_factory=list)
    tables: List[Dict[str, Any]] = field(default_factory=list)
    images: List[Dict[str, Any]] = field(default_factory=list)
    structured_data: Optional[Dict[str, Any]] = None
    errors: List[str] = field(default_factory=list)


class DocumentParser:
    """Unified document parser for multiple file formats."""
    
    def __init__(self, 
                 chunk_size: int = 1000,
                 chunk_overlap: int = 200,
                 extract_images: bool = True,
                 extract_tables: bool = True):
        """
        Initialize the document parser.
        
        Args:
            chunk_size: Maximum size of text chunks
            chunk_overlap: Number of characters to overlap between chunks
            extract_images: Whether to extract images from documents
            extract_tables: Whether to extract tables from documents
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.extract_images = extract_images
        self.extract_tables = extract_tables
        
        # Map file extensions to document types
        self.extension_map = {
            '.pdf': DocumentType.PDF,
            '.docx': DocumentType.WORD,
            '.pptx': DocumentType.POWERPOINT,
            '.txt': DocumentType.TEXT,
            '.md': DocumentType.MARKDOWN,
            '.html': DocumentType.HTML,
            '.htm': DocumentType.HTML,
            '.json': DocumentType.JSON,
            '.yaml': DocumentType.YAML,
            '.yml': DocumentType.YAML,
            '.csv': DocumentType.CSV,
            '.png': DocumentType.IMAGE,
            '.jpg': DocumentType.IMAGE,
            '.jpeg': DocumentType.IMAGE,
            '.gif': DocumentType.IMAGE,
            '.bmp': DocumentType.IMAGE,
        }
    
    def parse(self, file_path: Union[str, Path]) -> ParsedDocument:
        """
        Parse a document from file path.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            ParsedDocument: Parsed document with content and metadata
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Detect document type
        doc_type = self._detect_document_type(file_path)
        
        # Create base metadata
        metadata = self._extract_file_metadata(file_path, doc_type)
        
        # Parse based on document type
        if doc_type == DocumentType.PDF:
            return self._parse_pdf(file_path, metadata)
        elif doc_type == DocumentType.WORD:
            return self._parse_word(file_path, metadata)
        elif doc_type == DocumentType.POWERPOINT:
            return self._parse_powerpoint(file_path, metadata)
        elif doc_type == DocumentType.TEXT:
            return self._parse_text(file_path, metadata)
        elif doc_type == DocumentType.MARKDOWN:
            return self._parse_markdown(file_path, metadata)
        elif doc_type == DocumentType.HTML:
            return self._parse_html(file_path, metadata)
        elif doc_type == DocumentType.JSON:
            return self._parse_json(file_path, metadata)
        elif doc_type == DocumentType.YAML:
            return self._parse_yaml(file_path, metadata)
        elif doc_type == DocumentType.CSV:
            return self._parse_csv(file_path, metadata)
        elif doc_type == DocumentType.IMAGE:
            return self._parse_image(file_path, metadata)
        else:
            return self._parse_unknown(file_path, metadata)
    
    def _detect_document_type(self, file_path: Path) -> DocumentType:
        """Detect document type from file extension and MIME type."""
        extension = file_path.suffix.lower()
        
        # First try extension mapping
        if extension in self.extension_map:
            return self.extension_map[extension]
        
        # Fall back to MIME type detection
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if mime_type:
            if 'pdf' in mime_type:
                return DocumentType.PDF
            elif 'word' in mime_type or 'document' in mime_type:
                return DocumentType.WORD
            elif 'powerpoint' in mime_type or 'presentation' in mime_type:
                return DocumentType.POWERPOINT
            elif 'text' in mime_type:
                return DocumentType.TEXT
            elif 'html' in mime_type:
                return DocumentType.HTML
            elif 'json' in mime_type:
                return DocumentType.JSON
            elif 'yaml' in mime_type:
                return DocumentType.YAML
            elif 'csv' in mime_type:
                return DocumentType.CSV
            elif 'image' in mime_type:
                return DocumentType.IMAGE
        
        return DocumentType.UNKNOWN
    
    def _extract_file_metadata(self, file_path: Path, doc_type: DocumentType) -> DocumentMetadata:
        """Extract basic file metadata."""
        stat = file_path.stat()
        mime_type, _ = mimetypes.guess_type(str(file_path))
        
        return DocumentMetadata(
            file_path=str(file_path),
            file_name=file_path.name,
            file_size=stat.st_size,
            document_type=doc_type,
            mime_type=mime_type,
            created_at=datetime.fromtimestamp(stat.st_ctime),
            modified_at=datetime.fromtimestamp(stat.st_mtime)
        )
    
    def _parse_pdf(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse PDF document."""
        content = ""
        chunks = []
        tables = []
        images = []
        errors = []
        
        try:
            # Use pdfplumber for better text and table extraction
            with PDF.open(str(file_path)) as pdf:
                metadata.page_count = len(pdf.pages)
                
                # Extract metadata
                if pdf.metadata:
                    metadata.title = pdf.metadata.get('Title')
                    metadata.author = pdf.metadata.get('Author')
                    metadata.subject = pdf.metadata.get('Subject')
                    if pdf.metadata.get('Keywords'):
                        metadata.keywords = pdf.metadata.get('Keywords').split(',')
                
                # Process each page
                for page_num, page in enumerate(pdf.pages, 1):
                    try:
                        # Extract text
                        page_text = page.extract_text() or ""
                        content += page_text + "\n"
                        
                        # Extract tables
                        if self.extract_tables:
                            page_tables = page.extract_tables()
                            for table_idx, table in enumerate(page_tables):
                                if table:
                                    tables.append({
                                        'page': page_num,
                                        'table_index': table_idx,
                                        'data': table,
                                        'type': 'table'
                                    })
                        
                        # Extract images (if needed)
                        if self.extract_images and hasattr(page, 'images'):
                            for img_idx, img in enumerate(page.images):
                                images.append({
                                    'page': page_num,
                                    'image_index': img_idx,
                                    'bbox': img.get('bbox'),
                                    'type': 'image'
                                })
                    
                    except Exception as e:
                        errors.append(f"Error processing page {page_num}: {str(e)}")
        
        except Exception as e:
            errors.append(f"Error parsing PDF: {str(e)}")
            # Fallback to PyPDF2 if pdfplumber fails
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    metadata.page_count = len(pdf_reader.pages)
                    
                    for page_num, page in enumerate(pdf_reader.pages, 1):
                        page_text = page.extract_text()
                        content += page_text + "\n"
            except Exception as e2:
                errors.append(f"Fallback PDF parsing also failed: {str(e2)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            tables=tables,
            images=images,
            errors=errors
        )
    
    def _parse_word(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse Word document."""
        content = ""
        chunks = []
        tables = []
        images = []
        errors = []
        
        try:
            doc = WordDocument(str(file_path))
            
            # Extract metadata
            core_props = doc.core_properties
            metadata.title = core_props.title
            metadata.author = core_props.author
            metadata.subject = core_props.subject
            metadata.keywords = core_props.keywords.split(',') if core_props.keywords else []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                content += para.text + "\n"
            
            # Extract tables
            if self.extract_tables:
                for table_idx, table in enumerate(doc.tables):
                    table_data = []
                    for row in table.rows:
                        row_data = [cell.text for cell in row.cells]
                        table_data.append(row_data)
                    
                    tables.append({
                        'table_index': table_idx,
                        'data': table_data,
                        'type': 'table'
                    })
            
            # Note: Image extraction from Word docs requires more complex handling
            # and is not implemented in this basic version
            
        except Exception as e:
            errors.append(f"Error parsing Word document: {str(e)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            tables=tables,
            images=images,
            errors=errors
        )
    
    def _parse_powerpoint(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse PowerPoint presentation."""
        content = ""
        chunks = []
        tables = []
        images = []
        errors = []
        
        try:
            prs = Presentation(str(file_path))
            
            # Extract metadata
            core_props = prs.core_properties
            metadata.title = core_props.title
            metadata.author = core_props.author
            metadata.subject = core_props.subject
            metadata.keywords = core_props.keywords.split(',') if core_props.keywords else []
            metadata.page_count = len(prs.slides)
            
            # Extract slide content
            for slide_num, slide in enumerate(prs.slides, 1):
                slide_text = f"\n--- Slide {slide_num} ---\n"
                
                # Extract text from shapes
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        slide_text += shape.text + "\n"
                    
                    # Extract tables
                    if self.extract_tables and shape.has_table:
                        table_data = []
                        for row in shape.table.rows:
                            row_data = [cell.text for cell in row.cells]
                            table_data.append(row_data)
                        
                        tables.append({
                            'slide': slide_num,
                            'data': table_data,
                            'type': 'table'
                        })
                
                content += slide_text
        
        except Exception as e:
            errors.append(f"Error parsing PowerPoint: {str(e)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            tables=tables,
            images=images,
            errors=errors
        )
    
    def _parse_text(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse plain text file."""
        content = ""
        errors = []
        
        try:
            # Detect encoding
            with open(file_path, 'rb') as file:
                raw_data = file.read()
                result = chardet.detect(raw_data)
                encoding = result['encoding'] or 'utf-8'
                metadata.encoding = encoding
            
            # Read with detected encoding
            with open(file_path, 'r', encoding=encoding) as file:
                content = file.read()
        
        except Exception as e:
            errors.append(f"Error reading text file: {str(e)}")
            # Try with default encoding
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                    content = file.read()
            except Exception as e2:
                errors.append(f"Fallback text reading also failed: {str(e2)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            errors=errors
        )
    
    def _parse_markdown(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse Markdown file."""
        # First parse as text
        parsed = self._parse_text(file_path, metadata)
        
        # Convert markdown to HTML for structure extraction
        try:
            html_content = markdown.markdown(parsed.content, extensions=['tables', 'fenced_code'])
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract structured elements if needed
            if self.extract_tables:
                tables = []
                for table in soup.find_all('table'):
                    table_data = []
                    for row in table.find_all('tr'):
                        row_data = [cell.get_text(strip=True) for cell in row.find_all(['td', 'th'])]
                        table_data.append(row_data)
                    tables.append({
                        'data': table_data,
                        'type': 'table'
                    })
                parsed.tables = tables
        
        except Exception as e:
            parsed.errors.append(f"Error parsing Markdown structure: {str(e)}")
        
        return parsed
    
    def _parse_html(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse HTML file."""
        content = ""
        tables = []
        errors = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                html_content = file.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract text
            content = soup.get_text(separator='\n', strip=True)
            
            # Extract metadata
            if soup.title:
                metadata.title = soup.title.string
            
            # Extract meta tags
            for meta in soup.find_all('meta'):
                if meta.get('name') == 'author':
                    metadata.author = meta.get('content')
                elif meta.get('name') == 'keywords':
                    metadata.keywords = meta.get('content', '').split(',')
                elif meta.get('name') == 'description':
                    metadata.subject = meta.get('content')
            
            # Extract tables
            if self.extract_tables:
                for table in soup.find_all('table'):
                    table_data = []
                    for row in table.find_all('tr'):
                        row_data = [cell.get_text(strip=True) for cell in row.find_all(['td', 'th'])]
                        table_data.append(row_data)
                    tables.append({
                        'data': table_data,
                        'type': 'table'
                    })
        
        except Exception as e:
            errors.append(f"Error parsing HTML: {str(e)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            tables=tables,
            errors=errors
        )
    
    def _parse_json(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse JSON file."""
        content = ""
        structured_data = None
        errors = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                structured_data = json.load(file)
                content = json.dumps(structured_data, indent=2)
        
        except Exception as e:
            errors.append(f"Error parsing JSON: {str(e)}")
            # Try to read as text
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
            except Exception as e2:
                errors.append(f"Fallback text reading failed: {str(e2)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            structured_data=structured_data,
            errors=errors
        )
    
    def _parse_yaml(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse YAML file."""
        content = ""
        structured_data = None
        errors = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                structured_data = yaml.safe_load(file)
                content = yaml.dump(structured_data, default_flow_style=False)
        
        except Exception as e:
            errors.append(f"Error parsing YAML: {str(e)}")
            # Try to read as text
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
            except Exception as e2:
                errors.append(f"Fallback text reading failed: {str(e2)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            structured_data=structured_data,
            errors=errors
        )
    
    def _parse_csv(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse CSV file."""
        content = ""
        tables = []
        structured_data = []
        errors = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                csv_reader = csv.reader(file)
                rows = list(csv_reader)
                
                if rows:
                    # Store as table
                    tables.append({
                        'data': rows,
                        'type': 'csv'
                    })
                    
                    # Convert to structured data (list of dicts)
                    if len(rows) > 1:
                        headers = rows[0]
                        for row in rows[1:]:
                            structured_data.append(dict(zip(headers, row)))
                    
                    # Convert to text
                    content = '\n'.join([','.join(row) for row in rows])
        
        except Exception as e:
            errors.append(f"Error parsing CSV: {str(e)}")
        
        # Create chunks
        chunks = self._create_chunks(content, metadata)
        
        # Calculate word count
        metadata.word_count = len(content.split())
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            chunks=chunks,
            tables=tables,
            structured_data=structured_data,
            errors=errors
        )
    
    def _parse_image(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Parse image file (extract metadata and prepare for processing)."""
        images = []
        errors = []
        
        try:
            with Image.open(file_path) as img:
                # Extract image metadata
                img_info = {
                    'format': img.format,
                    'mode': img.mode,
                    'size': img.size,
                    'width': img.width,
                    'height': img.height,
                    'path': str(file_path),
                    'type': 'image'
                }
                
                # Extract EXIF data if available
                if hasattr(img, '_getexif') and img._getexif():
                    img_info['exif'] = img._getexif()
                
                # Convert to base64 for storage/transmission
                buffer = io.BytesIO()
                img.save(buffer, format=img.format or 'PNG')
                img_data = buffer.getvalue()
                img_info['base64'] = base64.b64encode(img_data).decode('utf-8')
                
                images.append(img_info)
                
                # Set content to description
                content = f"Image file: {file_path.name}\nFormat: {img.format}\nSize: {img.size}"
        
        except Exception as e:
            errors.append(f"Error parsing image: {str(e)}")
            content = f"Image file: {file_path.name} (failed to load)"
        
        return ParsedDocument(
            metadata=metadata,
            content=content,
            images=images,
            errors=errors
        )
    
    def _parse_unknown(self, file_path: Path, metadata: DocumentMetadata) -> ParsedDocument:
        """Attempt to parse unknown file type as text."""
        # Try to parse as text
        parsed = self._parse_text(file_path, metadata)
        parsed.errors.append(f"Unknown file type, attempted to parse as text")
        return parsed
    
    def _create_chunks(self, content: str, metadata: DocumentMetadata) -> List[DocumentChunk]:
        """Create overlapping chunks from content."""
        chunks = []
        
        if not content:
            return chunks
        
        # Split into chunks with overlap
        start = 0
        chunk_index = 0
        
        while start < len(content):
            # Calculate end position
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(content):
                # Look for sentence endings
                for sep in ['. ', '.\n', '! ', '!\n', '? ', '?\n']:
                    last_sep = content.rfind(sep, start, end)
                    if last_sep != -1:
                        end = last_sep + len(sep)
                        break
            
            # Create chunk
            chunk_text = content[start:end].strip()
            if chunk_text:
                chunk = DocumentChunk(
                    content=chunk_text,
                    chunk_index=chunk_index,
                    metadata={
                        'start_pos': start,
                        'end_pos': end,
                        'file_name': metadata.file_name
                    }
                )
                chunks.append(chunk)
                chunk_index += 1
            
            # Move start position with overlap
            start = end - self.chunk_overlap if end < len(content) else end
        
        return chunks
    
    def process_batch(self, file_paths: List[Union[str, Path]], 
                     parallel: bool = False) -> List[ParsedDocument]:
        """
        Process multiple documents.
        
        Args:
            file_paths: List of file paths to process
            parallel: Whether to process in parallel (requires multiprocessing)
            
        Returns:
            List of parsed documents
        """
        results = []
        
        if parallel:
            # Parallel processing could be implemented here
            # For now, fall back to sequential
            pass
        
        # Sequential processing
        for file_path in file_paths:
            try:
                parsed = self.parse(file_path)
                results.append(parsed)
            except Exception as e:
                # Create error document
                metadata = DocumentMetadata(
                    file_path=str(file_path),
                    file_name=Path(file_path).name if isinstance(file_path, (str, Path)) else "unknown",
                    file_size=0,
                    document_type=DocumentType.UNKNOWN
                )
                error_doc = ParsedDocument(
                    metadata=metadata,
                    content="",
                    errors=[f"Failed to parse document: {str(e)}"]
                )
                results.append(error_doc)
        
        return results
