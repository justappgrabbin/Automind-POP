import SwiftUI

struct WalkthroughView: View {
    @AppStorage("hasCompletedWalkthrough") private var hasCompletedWalkthrough = false
    @State private var currentPage = 0
    
    private let pages = [
        WalkthroughPage(
            title: "Discover Your Resonance",
            description: "Get personalized daily forecasts based on your unique energy patterns and cosmic alignments.",
            imageName: "sparkles"
        ),
        WalkthroughPage(
            title: "Track Your Journey",
            description: "Log your daily experiences and watch patterns emerge through micro-reflections.",
            imageName: "chart.line.uptrend.xyaxis"
        ),
        WalkthroughPage(
            title: "Connect in Pods",
            description: "Join dynamic groups formed by AI to share insights and grow together.",
            imageName: "person.3.fill"
        )
    ]
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            VStack(spacing: 0) {
                TabView(selection: $currentPage) {
                    ForEach(0..<pages.count, id: \.self) { index in
                        WalkthroughPageView(page: pages[index])
                            .tag(index)
                    }
                }
                .tabViewStyle(PageTabViewStyle(indexDisplayMode: .never))
                .gesture(
                    DragGesture()
                        .onEnded { value in
                            if value.translation.width < -50 && currentPage < pages.count - 1 {
                                withAnimation {
                                    currentPage += 1
                                }
                            } else if value.translation.width > 50 && currentPage > 0 {
                                withAnimation {
                                    currentPage -= 1
                                }
                            }
                        }
                )
                
                VStack(spacing: 20) {
                    // Page Indicators
                    HStack(spacing: 8) {
                        ForEach(0..<pages.count, id: \.self) { index in
                            Circle()
                                .fill(index == currentPage ? ThemeManager.accent : ThemeManager.secondaryText.opacity(0.3))
                                .frame(width: 8, height: 8)
                                .animation(.easeInOut, value: currentPage)
                        }
                    }
                    
                    // Navigation Buttons
                    HStack {
                        if currentPage > 0 {
                            Button("Previous") {
                                withAnimation {
                                    currentPage -= 1
                                }
                            }
                            .foregroundColor(ThemeManager.secondaryText)
                        }
                        
                        Spacer()
                        
                        Button("Skip") {
                            completeWalkthrough()
                        }
                        .foregroundColor(ThemeManager.secondaryText)
                        
                        Spacer()
                        
                        if currentPage < pages.count - 1 {
                            Button("Next") {
                                withAnimation {
                                    currentPage += 1
                                }
                            }
                            .foregroundColor(ThemeManager.accent)
                        } else {
                            Button("Get Started") {
                                completeWalkthrough()
                            }
                            .foregroundColor(ThemeManager.accent)
                            .fontWeight(.semibold)
                        }
                    }
                    .padding(.horizontal, 40)
                }
                .padding(.bottom, 50)
            }
        }
    }
    
    private func completeWalkthrough() {
        hasCompletedWalkthrough = true
    }
}

struct WalkthroughPage {
    let title: String
    let description: String
    let imageName: String
}

struct WalkthroughPageView: View {
    let page: WalkthroughPage
    
    var body: some View {
        VStack(spacing: 40) {
            Spacer()
            
            Image(systemName: page.imageName)
                .font(.system(size: 80))
                .foregroundColor(ThemeManager.accent)
            
            VStack(spacing: 20) {
                Text(page.title)
                    .font(.largeTitle)
                    .fontWeight(.bold)
                    .foregroundColor(ThemeManager.primaryText)
                    .multilineTextAlignment(.center)
                
                Text(page.description)
                    .font(.body)
                    .foregroundColor(ThemeManager.secondaryText)
                    .multilineTextAlignment(.center)
                    .padding(.horizontal, 40)
            }
            
            Spacer()
        }
    }
}

#Preview {
    WalkthroughView()
}