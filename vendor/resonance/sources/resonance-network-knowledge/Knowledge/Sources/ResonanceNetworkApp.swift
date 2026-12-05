import SwiftUI

@main
struct ResonanceNetworkApp: App {
    @AppStorage("isLoggedIn") private var isLoggedIn = false
    @AppStorage("hasCompletedWalkthrough") private var hasCompletedWalkthrough = false
    @AppStorage("hasCompletedOnboarding") private var hasCompletedOnboarding = false
    @StateObject private var eventManager = SimpleForegroundLogger.shared
    
    var body: some Scene {
        WindowGroup {
            NavigationStack {
                if !hasCompletedWalkthrough {
                    WalkthroughView()
                } else if !isLoggedIn {
                    WelcomeView()
                } else if !hasCompletedOnboarding {
                    BirthDataInputView()
                } else {
                    HomeDashboardView()
                }
            }
            .tint(ThemeManager.navigationText)
        }
    }
}