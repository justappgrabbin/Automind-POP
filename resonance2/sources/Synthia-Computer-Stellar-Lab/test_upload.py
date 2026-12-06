#!/usr/bin/env python3
"""
Test script to verify zip upload functionality
"""

import os
import zipfile
import tempfile
from file_manager import FileManager

def create_test_zip():
    """Create a test zip file with sample content"""
    with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_zip:
        with zipfile.ZipFile(temp_zip.name, 'w') as zf:
            # Add a text file
            zf.writestr('test_document.txt', 'This is a test consciousness document.\nIt contains wisdom for testing.')
            
            # Add a JSON file with Human Design-like data
            hd_data = '''{
    "type": "Manifestor",
    "strategy": "To Inform",
    "authority": "Emotional",
    "gates": [
        {"gate": 48, "line": 4, "planet": "Sun", "name": "The Well"},
        {"gate": 21, "line": 2, "planet": "Earth", "name": "The Hunter"}
    ],
    "centers": {
        "defined": ["Throat", "Heart"],
        "undefined": ["Sacral", "Spleen"]
    }
}'''
            zf.writestr('human_design_chart.json', hd_data)
            
            # Add a markdown file
            zf.writestr('consciousness_notes.md', '# Consciousness Notes\n\nThese are my spiritual insights and practices.')
        
        return temp_zip.name

def test_file_manager():
    """Test the FileManager zip processing"""
    print("Creating test zip file...")
    test_zip_path = create_test_zip()
    
    try:
        print(f"Test zip created: {test_zip_path}")
        print(f"File size: {os.path.getsize(test_zip_path)} bytes")
        
        # Test if it's a valid zip
        if zipfile.is_zipfile(test_zip_path):
            print("✓ Valid zip file")
            
            with zipfile.ZipFile(test_zip_path, 'r') as zf:
                files = zf.namelist()
                print(f"✓ Contains {len(files)} files: {files}")
        else:
            print("✗ Invalid zip file")
            return False
        
        # Test FileManager
        print("\nTesting FileManager...")
        file_manager = FileManager()
        
        # Create a mock uploaded file object
        class MockUploadedFile:
            def __init__(self, path):
                self.name = os.path.basename(path)
                with open(path, 'rb') as f:
                    self._content = f.read()
                self.size = len(self._content)
            
            def read(self):
                return self._content
            
            def seek(self, pos):
                pass
        
        mock_file = MockUploadedFile(test_zip_path)
        print(f"Mock file: {mock_file.name}, Size: {mock_file.size}")
        
        # Process the zip
        result = file_manager.process_zip_upload(mock_file, "test_user")
        
        print(f"\nProcessing result:")
        print(f"Success: {result.get('success')}")
        print(f"Files processed: {result.get('files_processed')}")
        
        if result.get('success'):
            print("✓ Zip processing successful")
            for file_info in result.get('files', []):
                print(f"  - {file_info.get('name')}: {file_info.get('type')}")
        else:
            print(f"✗ Zip processing failed: {result.get('error')}")
        
        return result.get('success', False)
        
    finally:
        # Cleanup
        if os.path.exists(test_zip_path):
            os.unlink(test_zip_path)
            print(f"\nCleaned up test file: {test_zip_path}")

if __name__ == "__main__":
    success = test_file_manager()
    print(f"\nOverall test result: {'PASS' if success else 'FAIL'}")