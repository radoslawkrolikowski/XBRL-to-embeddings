FROM public.ecr.aws/lambda/python:3.11

COPY requirements.txt ${LAMBDA_TASK_ROOT}
RUN pip install -r requirements.txt

COPY ./transformer_models/e5-small-v2/ /tmp/transformer_models
COPY . ${LAMBDA_TASK_ROOT}

RUN rm -rf ./transformer_models

CMD [ "main.lambda_handler" ]
