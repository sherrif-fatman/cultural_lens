# advance7/middleware.py

import re
from django.http import HttpResponseRedirect

class BlockIPAndKeywordMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.deny_ips = [
            r"185\.77\.72\.\d+", r"195\.245\.201\.\d+", r"151\.101\.0\.144", r"172\.67\.74\.200", 
            r"151\.101\.64\.\d+", r"151\.101\.128\.\d+", r"151\.101\.192\.\d+", r"37\.130\.232\.141",
            r"13\.107\.246\.40", r"13\.107\.213\.40", r"2a04:4e42::144", r"2a04:4e42:200::144",
            r"2a04:4e42:400::144", r"2a04:4e42:600::144", r"104\.26\.15\.243", r"172\.67\.74\.208",
            r"4\.26\.14\.243", r"77\.68\.12\.156", r"5\.44\.28\.87"
        ]
        self.deny_keywords = [
            'mhra', '.gov', 'asa', 'cap', 'trading standards', 'medicines', 'health', 'regulatory'
        ]

    def __call__(self, request):
        client_ip = self.get_client_ip(request)
        for deny_ip in self.deny_ips:
            if re.match(deny_ip, client_ip):
                return HttpResponseRedirect('https://www.matdom.co.uk/')
        for keyword in self.deny_keywords:
            if keyword.lower() in request.path.lower():
                return HttpResponseRedirect('https://www.matdom.co.uk/')
        return self.get_response(request)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
