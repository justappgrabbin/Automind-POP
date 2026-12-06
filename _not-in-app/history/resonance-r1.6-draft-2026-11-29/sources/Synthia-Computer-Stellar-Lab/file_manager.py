import os
import json
import zipfile
import tempfile
import shutil
from datetime import datetime
import streamlit as st
from data_manager import DataManager

class FileManager:
    def __init__(self):
        self.data_manager = DataManager()
        self.upload_dir = "data/uploads"
        self.ensure_upload_directory()
    
    def ensure_upload_directory(self):
        """Ensure upload directory exists"""
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)
    
    def process_zip_upload(self, uploaded_file, username):
        """Process uploaded zip file and extract contents"""
        try:
            # Validate file size (max 50MB)
            if uploaded_file.size > 50 * 1024 * 1024:
                return {
                    'success': False,
                    'error': 'File too large. Maximum size is 50MB.'
                }
            
            # Create temporary directory for extraction
            with tempfile.TemporaryDirectory() as temp_dir:
                # Save uploaded file temporarily
                zip_path = os.path.join(temp_dir, uploaded_file.name)
                
                # Read file content safely
                file_content = uploaded_file.read()
                uploaded_file.seek(0)  # Reset for potential re-reading
                
                with open(zip_path, "wb") as f:
                    f.write(file_content)
                
                # Validate zip file
                if not zipfile.is_zipfile(zip_path):
                    return {
                        'success': False,
                        'error': 'Invalid zip file format.'
                    }
                
                # Extract zip file with safety checks
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    # Check for zip bombs (too many files)
                    if len(zip_ref.namelist()) > 1000:
                        return {
                            'success': False,
                            'error': 'Too many files in zip (max 1000 files).'
                        }
                    
                    # Extract with path traversal protection
                    for member in zip_ref.namelist():
                        if os.path.isabs(member) or ".." in member:
                            continue  # Skip dangerous paths
                    
                    zip_ref.extractall(temp_dir)
                
                # Process extracted files
                extracted_files = []
                file_count = 0
                
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        if file.endswith('.zip') or file == uploaded_file.name:
                            continue  # Skip the original zip file
                        
                        file_count += 1
                        if file_count > 500:  # Limit processing
                            break
                        
                        file_path = os.path.join(root, file)
                        relative_path = os.path.relpath(file_path, temp_dir)
                        
                        # Skip hidden files and system files
                        if file.startswith('.') or file.startswith('__'):
                            continue
                        
                        # Determine file type and process accordingly
                        file_info = self.process_extracted_file(file_path, relative_path, username)
                        if file_info:
                            extracted_files.append(file_info)
                
                # Log the upload
                self.log_zip_upload(username, uploaded_file.name, extracted_files)
                
                return {
                    'success': True,
                    'files_processed': len(extracted_files),
                    'files': extracted_files,
                    'zip_name': uploaded_file.name,
                    'zip_size': uploaded_file.size
                }
                
        except zipfile.BadZipFile:
            return {
                'success': False,
                'error': 'Corrupted or invalid zip file.'
            }
        except PermissionError:
            return {
                'success': False,
                'error': 'Permission denied accessing file.'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Processing error: {str(e)}'
            }
    
    def process_extracted_file(self, file_path, relative_path, username):
        """Process individual extracted file based on type"""
        try:
            file_size = os.path.getsize(file_path)
            file_ext = os.path.splitext(file_path)[1].lower()
            
            # Skip very large files (>10MB)
            if file_size > 10 * 1024 * 1024:
                return {
                    'name': relative_path,
                    'type': 'skipped',
                    'reason': 'File too large',
                    'size': file_size
                }
            
            # Process text files for wisdom library
            if file_ext in ['.txt', '.md', '.pdf']:
                return self.process_text_file(file_path, relative_path, username)
            
            # Process image files
            elif file_ext in ['.jpg', '.jpeg', '.png', '.gif']:
                return self.process_image_file(file_path, relative_path, username)
            
            # Process JSON files for data import
            elif file_ext == '.json':
                return self.process_json_file(file_path, relative_path, username)
            
            # Other files - just log them
            else:
                return {
                    'name': relative_path,
                    'type': 'other',
                    'size': file_size,
                    'extension': file_ext
                }
                
        except Exception as e:
            return {
                'name': relative_path,
                'type': 'error',
                'error': str(e)
            }
    
    def process_text_file(self, file_path, relative_path, username):
        """Process text files for wisdom library"""
        try:
            # Read file content
            if file_path.endswith('.pdf'):
                # For PDF files, we'll just note them for now
                return {
                    'name': relative_path,
                    'type': 'pdf',
                    'status': 'noted',
                    'note': 'PDF processing not yet implemented'
                }
            else:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Try to extract title from filename or first line
                title = os.path.splitext(os.path.basename(relative_path))[0]
                if content and len(content) > 10:
                    first_lines = content.split('\n')[:3]
                    potential_title = next((line.strip() for line in first_lines if line.strip()), title)
                    if len(potential_title) < 100:  # Reasonable title length
                        title = potential_title
                
                # Add to wisdom library
                text_id = f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(relative_path)}"
                
                return {
                    'name': relative_path,
                    'type': 'text',
                    'title': title,
                    'content_length': len(content),
                    'text_id': text_id,
                    'status': 'ready_for_import'
                }
                
        except Exception as e:
            return {
                'name': relative_path,
                'type': 'text_error',
                'error': str(e)
            }
    
    def process_image_file(self, file_path, relative_path, username):
        """Process image files"""
        try:
            file_size = os.path.getsize(file_path)
            
            # Copy to uploads directory with unique name
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{username}_{timestamp}_{os.path.basename(relative_path)}"
            dest_path = os.path.join(self.upload_dir, filename)
            
            shutil.copy2(file_path, dest_path)
            
            return {
                'name': relative_path,
                'type': 'image',
                'size': file_size,
                'saved_as': filename,
                'status': 'uploaded'
            }
            
        except Exception as e:
            return {
                'name': relative_path,
                'type': 'image_error',
                'error': str(e)
            }
    
    def process_json_file(self, file_path, relative_path, username):
        """Process JSON files for potential data import"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Analyze JSON structure
            structure_info = self.analyze_json_structure(data)
            
            return {
                'name': relative_path,
                'type': 'json',
                'structure': structure_info,
                'status': 'analyzed'
            }
            
        except Exception as e:
            return {
                'name': relative_path,
                'type': 'json_error',
                'error': str(e)
            }
    
    def analyze_json_structure(self, data):
        """Analyze JSON data structure"""
        if isinstance(data, dict):
            keys = list(data.keys())
            return {
                'type': 'object',
                'keys': keys[:10],  # First 10 keys
                'total_keys': len(keys)
            }
        elif isinstance(data, list):
            return {
                'type': 'array',
                'length': len(data),
                'sample_item': type(data[0]).__name__ if data else None
            }
        else:
            return {
                'type': type(data).__name__,
                'value': str(data)[:100] if len(str(data)) > 100 else str(data)
            }
    
    def log_zip_upload(self, username, zip_filename, extracted_files):
        """Log zip file upload activity"""
        user_data = self.data_manager.get_user_data(username)
        if 'file_uploads' not in user_data:
            user_data['file_uploads'] = []
        
        upload_log = {
            'timestamp': datetime.now().isoformat(),
            'zip_filename': zip_filename,
            'files_processed': len(extracted_files),
            'files': extracted_files
        }
        
        user_data['file_uploads'].append(upload_log)
        
        # Keep only last 20 uploads
        if len(user_data['file_uploads']) > 20:
            user_data['file_uploads'] = user_data['file_uploads'][-20:]
        
        self.data_manager.update_user_data(username, user_data)
    
    def get_upload_history(self, username):
        """Get user's upload history"""
        user_data = self.data_manager.get_user_data(username)
        return user_data.get('file_uploads', [])
    
    def display_upload_results(self, results):
        """Display upload results in Streamlit"""
        if not results['success']:
            st.error(f"Upload failed: {results['error']}")
            return
        
        st.success(f"Zip file processed successfully! {results['files_processed']} files found.")
        
        # Categorize files
        text_files = [f for f in results['files'] if f['type'] == 'text']
        image_files = [f for f in results['files'] if f['type'] == 'image']
        json_files = [f for f in results['files'] if f['type'] == 'json']
        other_files = [f for f in results['files'] if f['type'] not in ['text', 'image', 'json']]
        
        # Display by category
        if text_files:
            st.subheader("Text Files (Ready for Wisdom Library)")
            for file in text_files:
                with st.expander(f"📄 {file['name']}"):
                    st.write(f"**Title:** {file['title']}")
                    st.write(f"**Content Length:** {file['content_length']} characters")
                    if st.button(f"Import to Wisdom Library", key=f"import_{file['text_id']}"):
                        st.info("Import functionality will be added shortly!")
        
        if image_files:
            st.subheader("Images")
            for file in image_files:
                with st.expander(f"🎨 {file['name']}"):
                    st.write(f"**Size:** {file['size']:,} bytes")
                    st.write(f"**Saved as:** {file['saved_as']}")
        
        if json_files:
            st.subheader("JSON Data Files")
            for file in json_files:
                with st.expander(f"📋 {file['name']}"):
                    st.write(f"**Structure:** {file['structure']['type']}")
                    if file['structure']['type'] == 'object':
                        st.write(f"**Keys:** {', '.join(file['structure']['keys'])}")
                    elif file['structure']['type'] == 'array':
                        st.write(f"**Length:** {file['structure']['length']}")
        
        if other_files:
            st.subheader("Other Files")
            for file in other_files:
                st.write(f"• {file['name']} ({file.get('extension', 'unknown')})")