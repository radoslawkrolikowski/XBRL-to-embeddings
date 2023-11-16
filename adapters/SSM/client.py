import boto3
 
class SSM:
    def __init__(self):
        self.client = boto3.client('ssm')
 
    def get_parameter(self, name: str, with_decryption: bool = False):
        response = self.client.get_parameter(
            Name=name,
            WithDecryption=with_decryption
        )
 
        value = response['Parameter']['Value']
 
        if not value:
            raise Exception(f'{name} parameter was not found in SSM')
         
        return value