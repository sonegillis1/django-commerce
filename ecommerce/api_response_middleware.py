class ApiResponseMiddleware:
    def __init__(self, get_response=None):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_template_response(self, request, response):
        if hasattr(response, "data") and not request.path.startswith("/api/schema"):
            print(response.data['non_field_errors'][0].code)
            if response.data and 'non_field_errors' in response.data:
                response.data = {
                    'erc': response.data["non_field_errors"][0].code,
                    'msg': response.data["non_field_errors"][0]
                }
            elif response.data and response.status_code == 400:
                response.data = {
                    'erc': 0,
                    'msg': {key: ''.join([error_str for error_str in value]) for key, value in response.data.items()}
                }
            elif response.data and response.status_code > 400:
                response.data = {
                    'erc': 0,
                    'msg': response.data['detail']
                }
            elif response.data:
                response.data = {
                    "erc": 1,
                    "msg": "success",
                    "total": response.data.get('count', 1),
                    "next": response.data.get('next'),
                    "data": response.data.get('results') if 'results' in response.data else response.data
                }
        return response
