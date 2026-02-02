{{/*
Expand the name of the chart.
*/}}
{{- define "mystery-gym-bingo.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "mystery-gym-bingo.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "mystery-gym-bingo.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "mystery-gym-bingo.labels" -}}
helm.sh/chart: {{ include "mystery-gym-bingo.chart" . }}
{{ include "mystery-gym-bingo.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "mystery-gym-bingo.selectorLabels" -}}
app.kubernetes.io/name: {{ include "mystery-gym-bingo.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Backend labels
*/}}
{{- define "mystery-gym-bingo.backend.labels" -}}
{{ include "mystery-gym-bingo.labels" . }}
app.kubernetes.io/component: backend
{{- end }}

{{/*
Backend selector labels
*/}}
{{- define "mystery-gym-bingo.backend.selectorLabels" -}}
{{ include "mystery-gym-bingo.selectorLabels" . }}
app.kubernetes.io/component: backend
{{- end }}

{{/*
MongoDB labels
*/}}
{{- define "mystery-gym-bingo.mongodb.labels" -}}
{{ include "mystery-gym-bingo.labels" . }}
app.kubernetes.io/component: mongodb
{{- end }}

{{/*
MongoDB selector labels
*/}}
{{- define "mystery-gym-bingo.mongodb.selectorLabels" -}}
{{ include "mystery-gym-bingo.selectorLabels" . }}
app.kubernetes.io/component: mongodb
{{- end }}

{{/*
Mongo Express labels
*/}}
{{- define "mystery-gym-bingo.mongoExpress.labels" -}}
{{ include "mystery-gym-bingo.labels" . }}
app.kubernetes.io/component: mongo-express
{{- end }}

{{/*
Mongo Express selector labels
*/}}
{{- define "mystery-gym-bingo.mongoExpress.selectorLabels" -}}
{{ include "mystery-gym-bingo.selectorLabels" . }}
app.kubernetes.io/component: mongo-express
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "mystery-gym-bingo.serviceAccountName" -}}
{{- $serviceAccount := default dict (index .Values "serviceAccount") -}}
{{- if ne (index $serviceAccount "create") false }}
{{- default (include "mystery-gym-bingo.fullname" .) (index $serviceAccount "name") }}
{{- else }}
{{- default "default" (index $serviceAccount "name") }}
{{- end }}
{{- end }}

{{/*
MongoDB connection string
*/}}
{{- define "mystery-gym-bingo.mongodb.url" -}}
{{- if .Values.mongodb.enabled }}
{{- printf "mongodb://%s:%s@%s-mongodb:27017/?authSource=admin" .Values.mongodb.auth.rootUsername .Values.mongodb.auth.rootPassword (include "mystery-gym-bingo.fullname" .) }}
{{- else }}
{{- .Values.backend.env.MONGODB_URL }}
{{- end }}
{{- end }}
