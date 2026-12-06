import json
import os
from typing import Dict, List, Any
from data_manager import DataManager
from auth import AuthManager

class SystemIntegration:
    def __init__(self):
        self.data_manager = DataManager()
        self.auth_manager = AuthManager()
        
    def clone_user_system(self, source_username: str, target_username: str, features_to_clone: List[str] = None):
        """Clone specific features from one user's system to another"""
        
        # Default features to clone if none specified
        if features_to_clone is None:
            features_to_clone = [
                'consciousness_data',
                'shadow_insights',
                'field_configurations',
                'body_interactions',
                'wisdom_texts',
                'chart_configurations'
            ]
        
        # Get source user data
        source_data = self.data_manager.get_user_data(source_username)
        if not source_data:
            return {'success': False, 'error': f'Source user {source_username} not found'}
        
        # Get target user data
        target_data = self.data_manager.get_user_data(target_username)
        if not target_data:
            return {'success': False, 'error': f'Target user {target_username} not found'}
        
        cloned_features = {}
        
        for feature in features_to_clone:
            if feature in source_data:
                cloned_features[feature] = source_data[feature]
        
        # Merge cloned features into target user
        for feature, data in cloned_features.items():
            if feature == 'consciousness_data':
                self._merge_consciousness_data(target_username, data)
            elif feature == 'shadow_insights':
                self._merge_shadow_insights(target_username, data)
            elif feature == 'field_configurations':
                self._merge_field_configurations(target_username, data)
            elif feature == 'body_interactions':
                self._merge_body_interactions(target_username, data)
            elif feature == 'wisdom_texts':
                self._merge_wisdom_texts(target_username, data)
            elif feature == 'chart_configurations':
                self._merge_chart_configurations(target_username, data)
        
        return {
            'success': True,
            'cloned_features': list(cloned_features.keys()),
            'target_user': target_username
        }
    
    def import_system_configuration(self, config_data: Dict, target_username: str):
        """Import system configuration from external data"""
        
        imported_components = []
        
        # Import consciousness body configurations
        if 'consciousness_bodies' in config_data:
            self._import_consciousness_bodies(target_username, config_data['consciousness_bodies'])
            imported_components.append('consciousness_bodies')
        
        # Import field friend configurations
        if 'field_friends' in config_data:
            self._import_field_friends(target_username, config_data['field_friends'])
            imported_components.append('field_friends')
        
        # Import glyph system configurations
        if 'glyph_system' in config_data:
            self._import_glyph_system(target_username, config_data['glyph_system'])
            imported_components.append('glyph_system')
        
        # Import embodiment configurations
        if 'embodiment_settings' in config_data:
            self._import_embodiment_settings(target_username, config_data['embodiment_settings'])
            imported_components.append('embodiment_settings')
        
        return {
            'success': True,
            'imported_components': imported_components,
            'target_user': target_username
        }
    
    def export_user_system(self, username: str, components: List[str] = None):
        """Export user's system configuration for cloning"""
        
        if components is None:
            components = [
                'consciousness_data',
                'shadow_insights', 
                'field_configurations',
                'body_interactions',
                'embodiment_patterns',
                'glyph_preferences',
                'chart_settings'
            ]
        
        user_data = self.data_manager.get_user_data(username)
        if not user_data:
            return {'success': False, 'error': f'User {username} not found'}
        
        export_data = {
            'username': username,
            'export_timestamp': self._get_timestamp(),
            'components': {}
        }
        
        for component in components:
            if component in user_data:
                export_data['components'][component] = user_data[component]
        
        return {
            'success': True,
            'export_data': export_data,
            'filename': f"{username}_system_export.json"
        }
    
    def _merge_consciousness_data(self, target_username: str, consciousness_data: Dict):
        """Merge consciousness tracking data"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'consciousness_data' not in current_data:
            current_data['consciousness_data'] = {}
        
        # Merge metrics while preserving target user's personal data
        if 'metrics' in consciousness_data:
            current_data['consciousness_data']['template_metrics'] = consciousness_data['metrics']
        
        if 'tracking_patterns' in consciousness_data:
            current_data['consciousness_data']['imported_patterns'] = consciousness_data['tracking_patterns']
        
        self.data_manager.update_user_data(target_username, current_data)
    
    def _merge_shadow_insights(self, target_username: str, shadow_data: Dict):
        """Merge shadow work insights and practices"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'shadow_insights' not in current_data:
            current_data['shadow_insights'] = {}
        
        # Import shadow work templates and practices
        if 'practices' in shadow_data:
            current_data['shadow_insights']['imported_practices'] = shadow_data['practices']
        
        if 'archetypes' in shadow_data:
            current_data['shadow_insights']['imported_archetypes'] = shadow_data['archetypes']
        
        self.data_manager.update_user_data(target_username, current_data)
    
    def _merge_field_configurations(self, target_username: str, field_data: Dict):
        """Merge field awareness configurations"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'field_configurations' not in current_data:
            current_data['field_configurations'] = {}
        
        # Import field tracking settings
        current_data['field_configurations']['imported_settings'] = field_data
        
        self.data_manager.update_user_data(target_username, current_data)
    
    def _merge_body_interactions(self, target_username: str, interaction_data: Dict):
        """Merge consciousness body interaction patterns"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'body_interactions' not in current_data:
            current_data['body_interactions'] = {}
        
        # Import interaction templates and patterns
        if 'templates' in interaction_data:
            current_data['body_interactions']['imported_templates'] = interaction_data['templates']
        
        self.data_manager.update_user_data(target_username, current_data)
    
    def _merge_wisdom_texts(self, target_username: str, wisdom_data: Dict):
        """Merge wisdom library content"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'wisdom_texts' not in current_data:
            current_data['wisdom_texts'] = {}
        
        # Import wisdom content
        current_data['wisdom_texts']['imported_content'] = wisdom_data
        
        self.data_manager.update_user_data(target_username, current_data)
    
    def _merge_chart_configurations(self, target_username: str, chart_data: Dict):
        """Merge chart calculation and display configurations"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'chart_configurations' not in current_data:
            current_data['chart_configurations'] = {}
        
        # Import chart settings
        current_data['chart_configurations']['imported_settings'] = chart_data
        
        self.data_manager.update_user_data(target_username, current_data)
    
    def _import_consciousness_bodies(self, target_username: str, body_config: Dict):
        """Import consciousness body configurations"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'imported_body_configs' not in current_data:
            current_data['imported_body_configs'] = {}
        
        current_data['imported_body_configs'] = body_config
        self.data_manager.update_user_data(target_username, current_data)
    
    def _import_field_friends(self, target_username: str, friends_config: Dict):
        """Import field friends configurations"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'imported_friends_configs' not in current_data:
            current_data['imported_friends_configs'] = {}
        
        current_data['imported_friends_configs'] = friends_config
        self.data_manager.update_user_data(target_username, current_data)
    
    def _import_glyph_system(self, target_username: str, glyph_config: Dict):
        """Import glyph system configurations"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'imported_glyph_configs' not in current_data:
            current_data['imported_glyph_configs'] = {}
        
        current_data['imported_glyph_configs'] = glyph_config
        self.data_manager.update_user_data(target_username, current_data)
    
    def _import_embodiment_settings(self, target_username: str, embodiment_config: Dict):
        """Import embodiment tracking settings"""
        current_data = self.data_manager.get_user_data(target_username)
        
        if 'imported_embodiment_configs' not in current_data:
            current_data['imported_embodiment_configs'] = {}
        
        current_data['imported_embodiment_configs'] = embodiment_config
        self.data_manager.update_user_data(target_username, current_data)
    
    def _get_timestamp(self):
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_available_users_for_cloning(self):
        """Get list of users available for system cloning"""
        users = self.auth_manager.load_users()
        return list(users.keys())
    
    def validate_clone_permissions(self, source_username: str, target_username: str):
        """Validate permissions for cloning between users"""
        # Add permission validation logic here
        # For now, allow cloning between any users
        return {'allowed': True, 'reason': 'Cloning permitted'}