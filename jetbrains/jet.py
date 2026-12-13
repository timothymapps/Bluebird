import zipfile,json
from pathlib import Path
from xml.etree import ElementTree as E
with zipfile.ZipFile('bluebird.jar','w',zipfile.ZIP_DEFLATED) as z:
 xml='<idea-plugin><id>bluebird.desktop.theme</id><name>Bluebird</name><version>1.0</version><vendor>Bluebird</vendor><description>Bluebird Day and Night for Ubuntu</description><idea-version since-build="263"/><depends>com.intellij.modules.platform</depends><extensions defaultExtensionNs="com.intellij">'
 for name in ['Night','Day']:
  dark=name=='Night'
  theme='Bluebird '+name
  xml+=f'<themeProvider id="{theme}" path="/{name}.theme.json" targetUi="islands"/>'
  bg,panel,fg,hover,sel,accent,editor,caret,line,muted=('0E1C38 142D51 E1EEFF 214472 2056A7 81EAFF 081838 7DF9FF 122B51 9EBBE1' if dark else 'E9F5FF F5FAFF 102D5B DAEFFF BCDCFF 123EC4 FFFEF6 123EC4 E8F4FF 446489').split()
  ui={'*':{'background':'#'+panel,'foreground':'#'+fg,'selectionBackground':'#'+sel,'selectionForeground':'#'+fg},'Panel.background':'#'+panel,'Tree.background':'#'+panel,'Tree.selectionBackground':'#'+sel,'EditorTabs.background':'#'+bg,'EditorTabs.underlinedTabBackground':'#'+editor,'EditorTabs.underlinedTabForeground':'#'+accent,'MainToolbar.background':'#'+bg,'ToolWindow.background':'#'+panel,'List.hoverBackground':'#'+hover,'Component.focusColor':'#'+accent,'MainWindow.background':'#'+bg}
  z.writestr(name+'.theme.json',json.dumps(dict(name=theme,dark=dark,author='Local',parentTheme='Islands Dark' if dark else 'Islands Light',editorScheme='/'+name+'.xml',ui=ui)))
  root=E.Element('scheme',name=theme,version='142',parent_scheme='Darcula' if dark else 'Default')
  colors=E.SubElement(root,'colors')
  for k,v in dict(CARET_COLOR=caret,CARET_ROW_COLOR=line,GUTTER_BACKGROUND=editor,LINE_NUMBERS_COLOR=muted,LINE_NUMBER_ON_CARET_ROW_COLOR=accent,SELECTION_BACKGROUND=sel,SELECTION_FOREGROUND=fg,CONSOLE_BACKGROUND=editor).items():E.SubElement(colors,'option',name=k,value=v)
  at=E.SubElement(root,'attributes')
  for key,opts in [('TEXT',dict(FOREGROUND=fg,BACKGROUND=editor)),('DEFAULT_KEYWORD',dict(FOREGROUND='92C6FF' if dark else '123EC4')),('DEFAULT_STRING',dict(FOREGROUND='76EAC5' if dark else '00653F')),('DEFAULT_LINE_COMMENT',dict(FOREGROUND=muted))]:
   node=E.SubElement(E.SubElement(at,'option',name=key),'value')
   for k,v in opts.items():E.SubElement(node,'option',name=k,value=v)
  z.writestr(name+'.xml',E.tostring(root))
 z.writestr('META-INF/plugin.xml',xml+'</extensions></idea-plugin>')
