import SwiftUI

struct ThemeManager {
    // Primary Colors
    static let primary = Color(red: 0.4, green: 0.2, blue: 0.8) // Deep purple
    static let secondary = Color(red: 0.9, green: 0.7, blue: 0.3) // Golden yellow
    static let accent = Color(red: 0.2, green: 0.8, blue: 0.6) // Teal
    
    // Background Colors
    static let background = Color(red: 0.05, green: 0.05, blue: 0.1) // Dark navy
    static let surface = Color(red: 0.1, green: 0.1, blue: 0.15) // Slightly lighter
    static let cardBackground = Color(red: 0.15, green: 0.15, blue: 0.2) // Card surface
    
    // Text Colors
    static let primaryText = Color.white
    static let secondaryText = Color(red: 0.8, green: 0.8, blue: 0.9)
    static let navigationText = Color.white
    
    // Status Colors
    static let success = Color.green
    static let warning = Color.orange
    static let error = Color.red
    
    // Gradient
    static let primaryGradient = LinearGradient(
        colors: [primary, accent],
        startPoint: .topLeading,
        endPoint: .bottomTrailing
    )
}