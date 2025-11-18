# GitHub Activity CLI 🌟

A beautiful command-line interface tool to fetch and display GitHub user activity with colorful output and advanced filtering.

![GitHub Activity CLI](https://img.shields.io/badge/Python-3.6+-blue.svg)
![CLI](https://img.shields.io/badge/CLI-Tool-green.svg)

## ✨ Features

- 🎯 **Fetch Recent Activity** - Get the latest GitHub events for any user
- 🎨 **Colorful Output** - Beautiful colored terminal output with emojis
- 🔍 **Advanced Filtering** - Filter events by type (PushEvent, IssuesEvent, etc.)
- ⚡ **Real-time** - Always get the most recent activity
- 🕒 **Relative Time** - See how long ago each event happened
- 🛡️ **Error Handling** - Graceful handling of API errors and invalid users

## 🚀 Quick Start

### Prerequisites
- Python 3.6 or higher
- Internet connection (for GitHub API access)

### Installation

1. Clone the repository:
``` 
git remote add origin https://github.com/ENG-M0H-S/github-activity-cli.git
cd github-activity-cli
Run the application directly:

https://roadmap.sh/projects/github-user-activity
 
python github_activity.py kamranahmedse
📖 Usage
Basic Usage
 
python github_activity.py <username>
Examples
 
# View recent activity for a user
python github_activity.py kamranahmedse

# Filter by event type
python github_activity.py torvalds --type PushEvent

# Limit number of events
python github_activity.py mojombo --limit 5

# Combine filters
python github_activity.py octocat --type IssuesEvent --limit 3
Advanced Filtering
 
# Only show push events
python github_activity.py <username> --type PushEvent

# Only show issues activity
python github_activity.py <username> --type IssuesEvent

# Only show repository stars
python github_activity.py <username> --type WatchEvent
Help Command
 
python github_activity.py --help
🎯 Supported Event Types
Event Type	Emoji	Description
PushEvent	🚀	Pushing commits to repository
IssuesEvent	📝	Opening/closing issues
WatchEvent	⭐	Starring repositories
CreateEvent	🆕	Creating repos/branches/tags
ForkEvent	🍴	Forking repositories
PullRequestEvent	🔀	PR activities
DeleteEvent	🗑️	Deleting branches/tags
ReleaseEvent	🎊	Creating releases
🛠️ Technical Details
Language: Python 3.6+

API: GitHub REST API v3

Dependencies: None (pure Python standard library)

Storage: No local storage, always fresh data

📋 API Reference
Uses the official GitHub API endpoint:


GET https://api.github.com/users/{username}/events
🤝 Contributing
Contributions are welcome! Here's how you can help:

Fork the repository

Create a feature branch (git checkout -b feature/amazing-feature)

Commit your changes (git commit -m 'Add amazing feature')

Push to the branch (git push origin feature/amazing-feature)

Open a Pull Request

🐛 Troubleshooting
Common Issues
User not found error:

 
❌ خطأ: المستخدم 'invaliduser' غير موجود!
Solution: Check the username spelling

API rate limit exceeded:

 
❌ خطأ: تم تجاوز حد طلبات GitHub API. حاول مرة أخرى لاحقاً.
Solution: Wait for rate limit reset (usually 1 hour)

Connection error:

 
❌ خطأ: خطأ في الاتصال: [Errno 8] nodename nor servname provided, or not known
Solution: Check your internet connection