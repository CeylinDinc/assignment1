class EventAnalyzer:
    def innit (self, events):
        self.events = events

    def get_joiners_multiple_meetings(self):
        joiners = {}
        for event in self.events:
            for joiner in event['joiners']:
                if joiner['email'] in joiners:
                    joiners[joiner['email']]['meetings_attended'] += 1
                else:
                    joiners[joiner['email']] = {
                        'full_name': joiner['name'],
                        'email': joiner['email'],
                        'meetings_attended': 1
                    }

        # Filtering joiners who attended at least 2 meetings
        filtered_joiners = [
            j for j in joiners.values() if j['meetings_attended'] >= 2
        ]
        return filtered_joiners
    
    def get_joiners_multiple_meetings_method(self):
     return self.get_joiners_multiple_meetings()