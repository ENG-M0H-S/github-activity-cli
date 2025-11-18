import sys
import json
import urllib.request
from urllib.error import HTTPError, URLError
from datetime import datetime

class GitHubActivity:
    def __init__(self, username):
        self.username = username
        self.api_url = f"https://api.github.com/users/{username}/events"
    
    def fetch_activity(self):
        """جلب البيانات من GitHub API"""
        try:
            # إنشاء request مع User-Agent header مطلوب من GitHub API
            headers = {
                'User-Agent': 'GitHub-Activity-CLI/1.0',
                'Accept': 'application/vnd.github.v3+json'
            }
            
            request = urllib.request.Request(self.api_url, headers=headers)
            
            # إرسال الطلب وجلب البيانات
            with urllib.request.urlopen(request) as response:
                data = response.read()
                encoding = response.info().get_content_charset('utf-8')
                events_data = json.loads(data.decode(encoding))
                return events_data
                
        except HTTPError as e:
            if e.code == 404:
                raise Exception(f"المستخدم '{self.username}' غير موجود!")
            elif e.code == 403:
                raise Exception("تم تجاوز حد طلبات GitHub API. حاول مرة أخرى لاحقاً.")
            else:
                raise Exception(f"خطأ في API: {e.code} - {e.reason}")
        except URLError as e:
            raise Exception(f"خطأ في الاتصال: {e.reason}")
        except Exception as e:
            raise Exception(f"خطأ غير متوقع: {str(e)}")
        
        
    def parse_events(self, events_data, event_type=None, limit=10):
        """تحويل JSON data إلى رسائل مقروءة مع إمكانية التصفية"""
        if not events_data:
            return ["لا يوجد نشاط حديث."]
        
        parsed_events = []
        event_count = 0
        
        for event in events_data:
            if event_count >= limit:
                break
                
            current_event_type = event.get('type')
            repo_name = event.get('repo', {}).get('name', 'Unknown')
            
            # تصفية حسب نوع الحدث إذا تم تحديده
            if event_type and current_event_type != event_type:
                continue
                
            message = self._parse_single_event(current_event_type, event, repo_name)
            if message:
                parsed_events.append(message)
                event_count += 1
        
        return parsed_events if parsed_events else ["لا يوجد نشاط يمكن عرضه."]
    
    def _parse_single_event(self, event_type, event_data, repo_name):
        """معالجة حدث فردي حسب نوعه"""
        try:
            # الحصول على وقت الحدث
            created_at = event_data.get('created_at', '')
            time_ago = self._format_time(created_at)
            
            message = None
            if event_type == 'PushEvent':
                message = self._parse_push_event(event_data, repo_name)
            elif event_type == 'IssuesEvent':
                message = self._parse_issues_event(event_data, repo_name)
            elif event_type == 'WatchEvent':
                message = self._parse_watch_event(event_data, repo_name)
            elif event_type == 'CreateEvent':
                message = self._parse_create_event(event_data, repo_name)
            elif event_type == 'ForkEvent':
                message = self._parse_fork_event(event_data, repo_name)
            elif event_type == 'PullRequestEvent':
                message = self._parse_pull_request_event(event_data, repo_name)
            elif event_type == 'DeleteEvent':
                message = self._parse_delete_event(event_data, repo_name)
            elif event_type == 'ReleaseEvent':
                message = self._parse_release_event(event_data, repo_name)
            
            if message:
                return f"{message} {Colors.WHITE}({time_ago} مضت){Colors.END}"
            return None
                
        except Exception as e:
            print(f"تحذير: خطأ في معالجة الحدث {event_type}: {e}")
            return None
        
    def _parse_push_event(self, event_data, repo_name):
        """معالجة حدث Push"""
        commits = event_data.get('payload', {}).get('commits', [])
        commit_count = len(commits)
        branch = event_data.get('payload', {}).get('ref', '').split('/')[-1]
        
        if commit_count == 1:
            commit_msg = commits[0].get('message', '')[:50]
            return f"{Colors.GREEN}🚀 Pushed{Colors.END} 1 commit to {Colors.BOLD}{repo_name}{Colors.END} ({Colors.CYAN}{branch}{Colors.END}) - {commit_msg}..."
        else:
            return f"{Colors.GREEN}🚀 Pushed{Colors.END} {commit_count} commits to {Colors.BOLD}{repo_name}{Colors.END} ({Colors.CYAN}{branch}{Colors.END})"

    def _parse_issues_event(self, event_data, repo_name):
        """معالجة حدث Issues"""
        action = event_data.get('payload', {}).get('action')
        issue = event_data.get('payload', {}).get('issue', {})
        issue_title = issue.get('title', '')[:40]
        
        color = Colors.YELLOW
        if action == 'opened':
            color = Colors.RED
        elif action == 'closed':
            color = Colors.GREEN
            
        if action == 'opened':
            return f"{color}📝 Opened{Colors.END} a new issue in {Colors.BOLD}{repo_name}{Colors.END} - {issue_title}..."
        elif action == 'closed':
            return f"{color}✅ Closed{Colors.END} an issue in {Colors.BOLD}{repo_name}{Colors.END} - {issue_title}..."
        else:
            return f"{color}📋 {action.capitalize()}{Colors.END} an issue in {Colors.BOLD}{repo_name}{Colors.END}"

    def _parse_watch_event(self, event_data, repo_name):
        """معالجة حدث Watch (Star)"""
        return f"{Colors.YELLOW}⭐ Starred{Colors.END} {Colors.BOLD}{repo_name}{Colors.END}"
    
    def _parse_issues_event(self, event_data, repo_name):
        """معالجة حدث Issues"""
        action = event_data.get('payload', {}).get('action')
        issue = event_data.get('payload', {}).get('issue', {})
        issue_title = issue.get('title', '')[:40]
        
        if action == 'opened':
            return f"📝 Opened a new issue in {repo_name} - {issue_title}..."
        elif action == 'closed':
            return f"✅ Closed an issue in {repo_name} - {issue_title}..."
        else:
            return f"📋 {action.capitalize()} an issue in {repo_name}"


    def _parse_create_event(self, event_data, repo_name):
        """معالجة حدث Create"""
        ref_type = event_data.get('payload', {}).get('ref_type')
        ref = event_data.get('payload', {}).get('ref', '')
        
        if ref_type == 'repository':
            return f"🆕 Created new repository {repo_name}"
        elif ref_type == 'branch':
            return f"🔄 Created new branch in {repo_name} - {ref}"
        elif ref_type == 'tag':
            return f"🏷️ Created new tag in {repo_name} - {ref}"
        else:
            return f"🆕 Created {ref_type} in {repo_name}"

    def _parse_fork_event(self, event_data, repo_name):
        """معالجة حدث Fork"""
        forkee = event_data.get('payload', {}).get('forkee', {}).get('full_name', 'unknown')
        return f"🍴 Forked {repo_name} to {forkee}"

    def _parse_pull_request_event(self, event_data, repo_name):
        """معالجة حدث Pull Request"""
        action = event_data.get('payload', {}).get('action')
        pr = event_data.get('payload', {}).get('pull_request', {})
        pr_title = pr.get('title', '')[:40]
        
        if action == 'opened':
            return f"🔀 Opened pull request in {repo_name} - {pr_title}..."
        elif action == 'closed':
            if pr.get('merged'):
                return f"🎉 Merged pull request in {repo_name} - {pr_title}..."
            else:
                return f"❌ Closed pull request in {repo_name} - {pr_title}..."
        else:
            return f"🔀 {action.capitalize()} pull request in {repo_name}"

    def _parse_delete_event(self, event_data, repo_name):
        """معالجة حدث Delete"""
        ref_type = event_data.get('payload', {}).get('ref_type')
        ref = event_data.get('payload', {}).get('ref', '')
        return f"🗑️ Deleted {ref_type} in {repo_name} - {ref}"

    def _parse_release_event(self, event_data, repo_name):
        """معالجة حدث Release"""
        release = event_data.get('payload', {}).get('release', {})
        release_name = release.get('name', '')[:30]
        return f"🎊 Created release in {repo_name} - {release_name}..."

    def _format_time(self, time_str):
        """تنسيق الوقت لعرض نسبي"""
        try:
            event_time = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
            now = datetime.now(event_time.tzinfo)
            diff = now - event_time
            
            if diff.days > 0:
                return f"{diff.days} يوم"
            elif diff.seconds >= 3600:
                hours = diff.seconds // 3600
                return f"{hours} ساعة"
            elif diff.seconds >= 60:
                minutes = diff.seconds // 60
                return f"{minutes} دقيقة"
            else:
                return "الآن"
        except:
            return time_str[:10]
        
class Colors:
    """ألوان للطباعة في Terminal"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def print_colored(text, color):
    """طباعة نص ملون"""
    print(f"{color}{text}{Colors.END}")
    
def main():
    """الدالة الرئيسية مع خيارات متقدمة"""
    # التحقق من خيار المساعدة أولاً
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h']:
        _print_usage()
        sys.exit(0)
    
    if len(sys.argv) < 2:
        _print_usage()
        sys.exit(1)
    
    username = sys.argv[1]
    
    # إذا كان المستخدم هو --help أو -h
    if username in ['--help', '-h']:
        _print_usage()
        sys.exit(0)
    
    # معالجة الخيارات الإضافية
    event_type = None
    limit = 10
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--type' and i + 1 < len(sys.argv):
            event_type = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--limit' and i + 1 < len(sys.argv):
            try:
                limit = int(sys.argv[i + 1])
                i += 2
            except ValueError:
                print_colored("❌ خطأ: يجب أن يكون الحد رقمًا صحيحًا", Colors.RED)
                sys.exit(1)
        elif sys.argv[i] in ['--help', '-h']:
            _print_usage()
            sys.exit(0)
        else:
            print_colored(f"❌ خطأ: خيار غير معروف '{sys.argv[i]}'", Colors.RED)
            _print_usage()
            sys.exit(1)
    
    tracker = GitHubActivity(username)
    
    try:
        print_colored(f"🔍 جلب النشاط للمستخدم: {username}...", Colors.CYAN)
        events_data = tracker.fetch_activity()
        
        if not events_data:
            print_colored("📭 لا يوجد نشاط حديث لهذا المستخدم.", Colors.YELLOW)
            sys.exit(0)
        
        print_colored("✅ تم جلب البيانات بنجاح!", Colors.GREEN)
        print_colored(f"📊 عدد الأحداث: {len(events_data)}", Colors.BLUE)
        
        # تحليل وعرض الأحداث
        parsed_events = tracker.parse_events(events_data, event_type, limit)
        
        title = f"🎯 آخر {len(parsed_events)} نشاط للمستخدم: {username}"
        if event_type:
            title += f" (مصفى حسب: {event_type})"
        
        print_colored(f"\n{title}", Colors.BOLD)
        print_colored("=" * 70, Colors.PURPLE)
        
        for i, event in enumerate(parsed_events, 1):
            print(f"{i}. {event}")
            
    except Exception as e:
        print_colored(f"❌ خطأ: {e}", Colors.RED)
        sys.exit(1)

def _print_usage():
    """طباعة طريقة الاستخدام المحسنة"""
    print_colored("🌐 GitHub User Activity Tracker", Colors.BOLD)
    print_colored("=" * 50, Colors.PURPLE)
    print("طريقة الاستخدام: python github_activity.py <username> [options]")
    print("\nخيارات:")
    print("  --type <event_type>    تصفية حسب نوع الحدث (PushEvent, IssuesEvent, etc.)")
    print("  --limit <number>       تحديد عدد الأحداث المعروضة (افتراضي: 10)")
    print("  --help, -h            عرض هذه المساعدة")
    print("\nأمثلة:")
    print("  python github_activity.py kamranahmedse")
    print("  python github_activity.py torvalds --type PushEvent --limit 5")
    print("  python github_activity.py mojombo --type IssuesEvent")
    print("\nأنواع الأحداث الشائعة: PushEvent, IssuesEvent, WatchEvent, CreateEvent, ForkEvent")
      
if __name__ == "__main__":
    main()
    
