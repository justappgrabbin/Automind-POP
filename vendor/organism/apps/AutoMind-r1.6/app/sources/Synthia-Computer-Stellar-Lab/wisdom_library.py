import json
import os
from datetime import datetime
import streamlit as st
from data_manager import DataManager

class WisdomLibrary:
    def __init__(self):
        self.data_manager = DataManager()
        self.wisdom_file = "data/wisdom_texts.json"
        self.ensure_wisdom_file()
    
    def ensure_wisdom_file(self):
        """Ensure wisdom texts file exists with initial content"""
        if not os.path.exists("data"):
            os.makedirs("data")
        
        if not os.path.exists(self.wisdom_file):
            initial_texts = {
                "texts": [
                    {
                        "id": "consciousness_basics",
                        "title": "Fundamentals of Consciousness",
                        "author": "Various Traditions",
                        "category": "Consciousness Studies",
                        "summary": "Core principles of consciousness exploration and development",
                        "content": """Consciousness is the fundamental fabric of reality, the field within which all experience arises. 

The journey of consciousness development involves:

1. **Awareness** - Recognizing the witness within all experience
2. **Integration** - Harmonizing different aspects of self
3. **Resonance** - Aligning with authentic frequency
4. **Embodiment** - Grounding higher awareness in daily life

Key Practices:
- Meditation and mindfulness
- Shadow work and integration
- Energy awareness and cultivation
- Service to collective evolution

Remember: Consciousness is not something you have, but something you are.""",
                        "upload_date": datetime.now().isoformat(),
                        "uploaded_by": "system"
                    },
                    {
                        "id": "nine_bodies_overview",
                        "title": "The Nine Bodies of Consciousness",
                        "author": "Kundalini Yoga Tradition",
                        "category": "Spiritual",
                        "summary": "Understanding the nine aspects of human consciousness",
                        "content": """The human being exists in nine bodies of consciousness:

**1. Soul Body** - The eternal essence carrying wisdom across lifetimes
**2. Mind Body** - The analytical and rational processing center
**3. Spirit Body** - Connection to universal consciousness
**4. Arcline Body** - Protective field and prayer line
**5. Physical Body** - Material vessel and earthly anchor
**6. Pranic Body** - Life force energy and breath
**7. Auric Body** - Electromagnetic field and magnetic presence
**8. Subtle Body** - Bridge between physical and spiritual realms
**9. Radiant Body** - Courage, radiance, and inner light

Each body has its own consciousness, needs, and gifts. True mastery comes from harmonizing all nine bodies into a unified field of awareness.

Practice: Spend time dialoguing with each body to understand its unique wisdom and current needs.""",
                        "upload_date": datetime.now().isoformat(),
                        "uploaded_by": "system"
                    }
                ]
            }
            
            with open(self.wisdom_file, 'w') as f:
                json.dump(initial_texts, f, indent=2)
    
    def load_wisdom_texts(self):
        """Load wisdom texts from JSON file"""
        try:
            with open(self.wisdom_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"texts": []}
    
    def save_wisdom_texts(self, texts_data):
        """Save wisdom texts to JSON file"""
        with open(self.wisdom_file, 'w') as f:
            json.dump(texts_data, f, indent=2)
    
    def get_all_texts(self):
        """Get all wisdom texts"""
        data = self.load_wisdom_texts()
        return data.get("texts", [])
    
    def get_text_by_id(self, text_id):
        """Get specific text by ID"""
        texts = self.get_all_texts()
        for text in texts:
            if text.get("id") == text_id:
                return text
        return None
    
    def upload_text(self, title, author, category, uploaded_file, username):
        """Upload new wisdom text"""
        try:
            # Read file content
            if uploaded_file.type == "text/plain":
                content = str(uploaded_file.read(), "utf-8")
            elif uploaded_file.type == "application/pdf":
                # For PDF files, you'd need a PDF reader library
                # For now, return error message
                st.error("PDF upload not yet supported. Please upload as text file.")
                return False
            else:
                st.error("Unsupported file type. Please upload .txt files.")
                return False
            
            # Generate unique ID
            text_id = f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Create text entry
            new_text = {
                "id": text_id,
                "title": title,
                "author": author,
                "category": category,
                "summary": self.generate_summary(content),
                "content": content,
                "upload_date": datetime.now().isoformat(),
                "uploaded_by": username
            }
            
            # Add to texts
            texts_data = self.load_wisdom_texts()
            texts_data["texts"].append(new_text)
            self.save_wisdom_texts(texts_data)
            
            return True
            
        except Exception as e:
            st.error(f"Upload failed: {str(e)}")
            return False
    
    def generate_summary(self, content):
        """Generate summary of text content"""
        # Simple summary generation
        sentences = content.split('.')[:3]  # First 3 sentences
        summary = '. '.join(sentences).strip()
        
        if len(summary) > 200:
            summary = summary[:200] + "..."
        
        return summary if summary else "Summary not available"
    
    def search_texts(self, query):
        """Search through wisdom texts"""
        texts = self.get_all_texts()
        results = []
        
        query_lower = query.lower()
        
        for text in texts:
            score = 0
            excerpt = ""
            
            # Search in title (higher weight)
            if query_lower in text.get("title", "").lower():
                score += 3
                excerpt = text.get("title", "")
            
            # Search in content
            content = text.get("content", "")
            if query_lower in content.lower():
                score += 1
                
                # Find excerpt around the query
                content_lower = content.lower()
                query_pos = content_lower.find(query_lower)
                if query_pos != -1:
                    start = max(0, query_pos - 100)
                    end = min(len(content), query_pos + 100)
                    excerpt = "..." + content[start:end] + "..."
            
            # Search in summary
            if query_lower in text.get("summary", "").lower():
                score += 2
                if not excerpt:
                    excerpt = text.get("summary", "")
            
            # Search in author
            if query_lower in text.get("author", "").lower():
                score += 1
            
            # Search in category
            if query_lower in text.get("category", "").lower():
                score += 1
            
            if score > 0:
                results.append({
                    "title": text.get("title", ""),
                    "author": text.get("author", ""),
                    "category": text.get("category", ""),
                    "score": score,
                    "excerpt": excerpt or text.get("summary", ""),
                    "id": text.get("id", "")
                })
        
        # Sort by relevance score
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return results
    
    def display_text(self, text_id):
        """Display full text content"""
        text = self.get_text_by_id(text_id)
        
        if not text:
            st.error("Text not found")
            return
        
        st.title(text.get("title", "Untitled"))
        st.write(f"**Author:** {text.get('author', 'Unknown')}")
        st.write(f"**Category:** {text.get('category', 'Uncategorized')}")
        st.write(f"**Uploaded:** {text.get('upload_date', 'Unknown')}")
        
        st.markdown("---")
        
        # Display content with better formatting
        content = text.get("content", "")
        
        # Simple formatting improvements
        formatted_content = content.replace('\n\n', '\n\n')  # Preserve paragraphs
        
        st.markdown(formatted_content)
        
        # Add to user's reading history
        if hasattr(st.session_state, 'username'):
            self.data_manager.log_reading_activity(
                st.session_state.username, 
                text_id, 
                text.get("title", "")
            )
    
    def get_texts_by_category(self, category):
        """Get texts filtered by category"""
        texts = self.get_all_texts()
        return [text for text in texts if text.get("category") == category]
    
    def get_user_uploads(self, username):
        """Get texts uploaded by specific user"""
        texts = self.get_all_texts()
        return [text for text in texts if text.get("uploaded_by") == username]
    
    def delete_text(self, text_id, username):
        """Delete a text (only by uploader or admin)"""
        texts_data = self.load_wisdom_texts()
        texts = texts_data.get("texts", [])
        
        for i, text in enumerate(texts):
            if text.get("id") == text_id:
                # Check permissions
                if text.get("uploaded_by") == username or username == "admin":
                    del texts[i]
                    self.save_wisdom_texts(texts_data)
                    return True
                else:
                    return False
        
        return False
    
    def get_reading_recommendations(self, username):
        """Get personalized reading recommendations"""
        user_data = self.data_manager.get_user_data(username)
        consciousness_data = user_data.get('consciousness_data', {})
        
        recommendations = []
        texts = self.get_all_texts()
        
        # Recommend based on consciousness metrics
        resonance = consciousness_data.get('resonance', 5.0)
        integration = consciousness_data.get('integration', 5.0)
        distortion = consciousness_data.get('distortion', 5.0)
        
        if resonance < 5:
            # Low resonance - recommend foundational texts
            foundational = [t for t in texts if 'basic' in t.get('title', '').lower() 
                          or 'fundamental' in t.get('title', '').lower()]
            recommendations.extend(foundational[:2])
        
        if integration < 5:
            # Low integration - recommend integration practices
            integration_texts = [t for t in texts if 'integration' in t.get('content', '').lower() 
                               or 'shadow' in t.get('content', '').lower()]
            recommendations.extend(integration_texts[:2])
        
        if distortion > 7:
            # High distortion - recommend clearing practices
            clearing_texts = [t for t in texts if 'clear' in t.get('content', '').lower() 
                            or 'protection' in t.get('content', '').lower()]
            recommendations.extend(clearing_texts[:2])
        
        # Remove duplicates and limit
        seen_ids = set()
        unique_recommendations = []
        for text in recommendations:
            if text.get('id') not in seen_ids:
                unique_recommendations.append(text)
                seen_ids.add(text.get('id'))
        
        return unique_recommendations[:5]  # Top 5 recommendations
