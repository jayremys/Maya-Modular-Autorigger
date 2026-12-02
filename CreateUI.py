from builtins import print

import maya.cmds as cmds

'''  
    Script:     CreateUI
    Version:    v03d
    Author:     Jeremy Baranda
    Website:    baranda3d.com

    Descr:      creates UI base from a class call
                each button either modifies a variable or
                calls a modular rigging function

'''

class Modular_AutoRigger(object):
        
    # Initialize self
    def __init__(self):
        # Window needs a name   
        self.window = "Modular_AutoRigger"
        self.title = "Modular Autorigging Toolkit"
        self.size = (400, 400)
            
        # On initialization, checks if the window exists already
        if cmds.window(self.window, exists = True):
            # If old window exists already, delete the old one
            cmds.deleteUI(self.window, window=True)
            
        # Create the new window
        self.window = cmds.window(
                            self.window,
                            title=self.title,
                            widthHeight=self.size
                        )

        cmds.columnLayout(adjustableColumn = True)

        # Create Title
        cmds.text(self.title)
        cmds.separator(height = 20)

        cmds.text(
            'Hit "Enter" after editing values to apply changes',
            font = 'plainLabelFont',
            height = 20
        )
        #
        # Initialize general auto-rig variables
        #
        self.temp_selectedJoints = []
        self.objects = []
        self.attributes = []
        self.selection = []
        self.temp_selection = []

        #                           #
        # INITIALIZE JOINTS SECTION #
        #                           #
        
        self.jointLocatorData = {}
        self.jointGroupsCreated = []
        self.created_joints_dict = {}
        
        self.jointLocators = cmds.button(
                                label = 'Create Joint Locators',
                                command = self.createJointLocators,
                            )

        self.jointRadius = 1.0
        
        self.newJointRadius = cmds.floatFieldGrp(
                                        label = 'Joint Radius',
                                        value1 = 1.0,
                                        columnAlign = [2,'center'],
                                        columnWidth = (2, 50),
                                        adjustableColumn = True,
                                        changeCommand = self.setJointRadius  
                                    )

        self.jointOrient = 'z'
        self.otherJointOrient = 'y'

        cmds.text(
                    'Primary Axis is Always X. Choose Y or Z for secondary axis',
                    font = 'plainLabelFont',
                    height = 20
                )

        self.newJointOrient = cmds.optionMenu(
                                        label = 'Secondary Axis',
                                        changeCommand = self.changeJointOrient
                                    )

        cmds.menuItem(label = 'Z')
        cmds.menuItem(label = 'Y')

        self.newJoints = cmds.button(
                            label = 'Create Joints',
                            command = self.createJoints
                        )

        """
        self.createJointChain = cmds.textFieldButtonGrp(
                                    label='Joint Orientation (xyz, xzy, etc)',
                                    text = '',
                                    columnAlign = [1,'left'],
                                    changeCommand = self.testRotationOrder,
                                    buttonLabel = 'Create FK Controls',
                                    buttonCommand= self.defaultButtonPush
                                )
        """

        #
        # Create Controls Section
        #

        self.rotationOrder = 'Inherit'
        self.SDKGroupAmount = 0
        self.controlRadius = 1.0

        self.newRotationOrder = cmds.textFieldGrp(
                                    label='Controls Rotation Order (XYZ, ZXY, etc)',
                                    text = 'Inherit',
                                    columnAlign = [2,'center'],
                                    columnWidth = (2, 50),
                                    adjustableColumn = True,
                                    changeCommand = self.changeRotationOrder,
                                )

        self.newSDKGroupAmount = cmds.intFieldGrp(
                                    label= 'Set Driven Key Groups',
                                    columnAlign = [2,'center'],
                                    columnWidth = (2, 50),
                                    adjustableColumn = True,
                                    changeCommand = self.setSDKGroups
                                )

        self.newControlRadius = cmds.floatFieldGrp(
                                    label = 'Control Curve Radius',
                                    value1 = 1.0,
                                    columnAlign = [2,'center'],
                                    columnWidth = (2, 50),
                                    adjustableColumn = True,
                                    changeCommand = self.setControlRadius
                                            
                                )
        
        self.FKControls = cmds.button(
                            label = 'Create FK Controls',
                            command = self.createFKControls
                        )   
        self.deleteCreated = cmds.button(
                                label = 'Delete FK Controls',
                                command = self.deleteControls
                            )
        


        
        # Show our new window
        cmds.showWindow()

    def defaultButtonPush(self, *args):
        print ('Button 1 was pushed.')



    def setSDKGroups(self, *args):
        newSDKamt = cmds.intFieldGrp(
                        self.newSDKGroupAmount,
                        query = True,
                        value1 = True
                    )
        if newSDKamt < 0:
            cmds.warning("SDK Group amount must be greater than or equal to zero.")
            return []
        print(f"SDK Grp Amt: '{newSDKamt}'")
        self.SDKGroupAmount = newSDKamt

    def changeRotationOrder(self, *args):
        '''
            Apply rotation order any selected objects.
    
            item_id is:
                1 = Inherit
                2 = XYZ
                3 = YZX
                4 = ZXY
                5 = XZY
                6 = YXZ
                7 = ZYX
        '''
        
        rotation_orders = [
            "xyz",
            "yzx",
            "zxy",
            "xzy",
            "yxz",
            "zyx"
        ]

        self.rotationOrder =  (
                            cmds.textFieldGrp(
                                self.newRotationOrder,
                                query = True,
                                text = True
                            )
                        ).strip().lower()
        print('New Rotation Order: ' + self.rotationOrder)

        # Warning data to see if rotation order is valid
        warning = True

        # Loop through list of possible rotation orders 
        for rotOrder in rotation_orders:
            # Breaks if rot order value is reset to inherit
            if self.rotationOrder ==  'inherit':
                warning = False
                break
            
            # Check if new rotation order exists in order list
            elif self.rotationOrder == rotOrder and self.rotationOrder != 'inherit':
                warning = False
                break

        # Sends warning and sets rotation order to default value
        if warning:
            cmds.warning('New rotation order not valid. Rotation orders will be set to inherit.')
            self.rotationOrder = 'inherit'

        # Gets currently selected object
        child = self.selection
        
        # Gets parent of child object (last selected object) and matches rotation orders
        if self.rotationOrder == 'inherit':
            parent = self.temp_selection
            jointRotOrder_index = cmds.getAttr(parent+'.rotateOrder')
            self.rotationOrder = rotation_orders[jointRotOrder_index]
            print(f'Rotation order set to{self.rotationOrder}')

        # Double cbecks if object exists
        if cmds.objExists(child):
            # Sets rotation order of child object to new rotation order
            cmds.xform(
                child,
                rotateOrder = self.rotationOrder,
                preserve = True
            )

    def connectAttribute(self, *args):
        '''
            intended for use when connecting lots of attributes.
            instead of calling connectAttr() function, call this function
            first need to create a list of all the objects and connections
            that need to be connected.
            optionally recursively to save code space

            useful for creating the FKIK switch, handposer, or any
            function that requires lots of attribute connections
        '''

        objects = self.objects
        attributes = self.attributes

        if len(objects) != len(attributes):
            cmds.warning("Your lists of objects and their attributes are not the same length ")
            return []
        
        for x in range(len(objects)-1):
            y = x + 1
            cmds.connectAttr(
                    f'{objects[x]}.f{attributes[x]}',
                    f'{objects[y]}.f{attributes[y]}',
            )

        self.objects = []
        self.attributes = []

    def setControlRadius(self, *args):
        radius = cmds.floatFieldGrp(
                        self.newControlRadius,
                        query = True,
                        value1 = True
                    )
        if radius <= 0:
            cmds.warning("Radius must be greater than zero.")
            return []
        self.controlRadius = radius

    def setJointRadius(self, *args):
            
            # Query the float field button in __init__ for what radius to set
            radius = cmds.floatFieldGrp(
                            self.newJointRadius,
                            query = True,
                            value1 = True
                        )
            
            # Make sure radius is not 0 and is positive
            if radius <= 0:
                cmds.warning("Radius must be greater than zero.")
                return []

            # Sets joint radius
            self.jointRadius = radius


    def createJointData(self, *args):
        '''
            create position lists & tuples for where joints are going to be located.
            adds created joint data to self.jointLocatorData
            returns nothing

            future:
            some sort of customization between:
                number of joints option
                    dynamically createsa chain (min 2 jts) that can have more added in between
                        --> can add twist joints or joints to an existing chain
                name of joints
        '''

        #
        # Default positions and names of spine
        #

        # 5 Chain
        self.jointLocatorData['spine_positions'] = [
            (0, 100, 0),  # spine base (hip height)
            (0, 110, -1),  # spine_01
            (0, 120, -1.5),  # spine_02
            (0, 130, -1),  # spine_03
            (0, 140, 0),  # chest
        ]
        
        self.jointLocatorData['spine_names'] = [
            'spine_01_base',
            'spine_02',
            'spine_03',
            'spine_04',
            'spine_05',
        ]
        self.jointGroupsCreated.append('spine')

        # Default positions and names of neck
        self.jointLocatorData['neck_positions'] = [
            (0, 140, 0),
            (0, 148, 1),
            (0, 156, 0),
            (0, 160, 0)
        ]
        self.jointLocatorData['neck_names'] = [
            'C_neck_01_base', 
            'C_neck_02',
            'C_head_01',
            'C_head_02'
        ]
        self.jointGroupsCreated.append('neck')

        # Default positions and names of left arm
        # T-Pose
        self.jointLocatorData['arm_positions'] = [
            (15, 135, 0),  # shoulder
            (40, 135, -5),  # elbow
            (65, 135, 0),  # wrist
        ]
        self.jointLocatorData['arm_names'] = [
            'arm_shoulder_Left',
            'arm_elbow_Left',
            'arm_wrist_Left',
        ]
        self.jointGroupsCreated.append('arm')


    def createJointLocators(self, *args):
        '''
            Calling this function creates locators
            in the scene where each joint will be
        '''
        # Create joint data if it doesn't exist already
        if not self.jointLocatorData:
            self.createJointData()
            print(self.jointLocatorData)

        index = 0
        
        # Iterate through locator data create locators for each set of two (position and name)
        for key, positions in self.jointLocatorData.items():
            # Only iterate this loop if the current key is a position
            if not key.endswith('_positions'):
                continue

            # Get key for list of locator names for current loop
            names_key = key.replace('_positions','_names')
            names = self.jointLocatorData.get(names_key)

            # Creates warning and continues to loop if no names exist
            if names == None:
                cmds.warning("Missing matching name data:"f"{names_key}")
                continue

            # Checks if dictionary has valid (matching) position and name data
            if len(positions) != len(names):
                cmds.warning("Number of positions does not match number of names")
                continue

            cmds.group(
                empty=True,
                name = 'joint_locators_GRP'
            )
            
            # Creates locator for each name and position
            for name, position in zip(names, positions):
                # Creates locator
                locator = cmds.spaceLocator(name=name)[0]
                # Moves locator to data position
                cmds.xform(locator, worldSpace=True, translation=position)
                # Parents new locator to joint locator group
                cmds.parent(locator,'joint_locators_GRP')

    def getFirstOrLastString(self, str, first=True, *args):
        '''
            Receives a string and isolates first or last word
            Cuts til nearest underscore _
            Sends back the cutoff string
        '''
        splitString = str.split('_')

        # By default, returns first string
        if first:
            return splitString[0]

        # If specified, returns last string
        length = len(splitString)
        return splitString[length-1]

    def changeJointOrient(self, *args):
        newJointOrient =  (
                            cmds.optionMenu(
                                self.newJointOrient,
                                query = True,
                                value = True
                            )
                        ).strip().lower()
        if newJointOrient not in ['y', 'z']:
            cmds.warning('New joint orientation not valid. Joint orientation will be set to z.')
            newJointOrient = 'z'
        self.jointOrient = newJointOrient
        print('New Joint Orientation: ' + self.jointOrient)
        

    def createJoints(self, *args):

        # Create joint data if it doesn't exist already
        if not self.jointLocatorData:
            self.createJointData()

        # Determine joint orientation
        if self.jointOrient == 'y':
            orient_order = 'xyz'
            secondary_axis = 'yup'

        elif self.jointOrient == 'z':
            orient_order = 'xzy'
            secondary_axis = 'zup'

        else:
            cmds.warning("Invalid joint orientation.")


        # Start collecting joint data to parent later
        # Initialize dictionary
        jointGroups = self.jointGroupsCreated
        createdJointDict = self.created_joints_dict

        # Add joint groups to joint dictionary
        for group in jointGroups:
            createdJointDict[group] = []

        # Initiate list of joints to add to joint groups
        all_created_joints = []
        
        for key, positions in self.jointLocatorData.items():
    
            # Only process position entries
            if not key.endswith('_positions'):
                continue
    
            # Retrieve corresponding joint names
            # Remove '_positions' from name to find names key in dictionary
            module = key.replace('_positions', '')
            names = self.jointLocatorData.get(f'{module}_names')
    
            # Validate data
            if names is None or len(names) != len(positions):
                cmds.warning(f"Invalid joint data for {module}.")
                continue
    
            if len(names) < 2:
                cmds.warning(f"{module} requires at least two joints.")
                continue
    
            # Create individual joint chain
            module_joints = []
            

            # Create joints based on names and positions
            for name, position in zip(names, positions):
    
                cmds.select(clear=True)
    
                joint = cmds.joint(
                    name=name,
                    position=position,
                    radius=self.jointRadius
                )

                module_joints.append(joint)

            prefix = self.getFirstOrLastString(module_joints[0])

            createdJointDict[prefix] = module_joints

            # Establish hierarchy
            for i in range(1, len(module_joints)):
    
                cmds.parent(
                    module_joints[i],
                    module_joints[i-1]
                )
    
            # Orient the joint chain
            cmds.joint(
                module_joints[0],
                edit=True,
                orientJoint=orient_order,
                secondaryAxisOrient=secondary_axis,
                zeroScaleOrient=True,
                children=True
            )

            # Get's prefix to determine which dictionary to add joints to
            firstString = self.getFirstOrLastString((module_joints[0]))
            # If prefix is a joint group name, add the created joints
            if firstString in createdJointDict.keys():
                createdJointDict[firstString].append(module_joints)

            # Add to list of all craeted joints
            all_created_joints.extend(module_joints)

        # Store results
        self.created_joints = all_created_joints

        # parent first and last joints to different dictionary values
        spine_grp = createdJointDict.get('spine')
        neck_grp = createdJointDict.get('neck')
        arm_grp = createdJointDict.get('arm')

        #parent spine to neck and arm
        cmds.parent(spine_grp[0], neck_grp[-1])
        cmds.parent(spine_grp[0], arm_grp[-1])
    
        # Select newly created joints
        if all_created_joints:
            cmds.select(all_created_joints, replace=True)

    def createFKControls(self, *args):

        self.selection = cmds.ls(sl=True)
        
        selected = self.selection

        self.temp_selectedJoints = selected
        
        if len(selected) == 0:
            cmds.warning("Select at least one joint.")
            return []

        last_ctrl = None
        created_ctrls = []

        self.selection = []
        
        # group each joint into a offset group
        for x in range(len(selected)):

            obj = selected[x]

            # sends object and creates empty group with matching pivot
            offset_name = (obj+'_offset_GRP')
            if x == 0:
                self.selection = [offset_name]


            offset_grp = cmds.group(obj, empty=True, name=offset_name)
            
            # matches grp transforms to obj
            cmds.matchTransform(offset_name,obj)
            
            #prep groups
            created_grps = [offset_grp]
            parent_grp = offset_grp

            # set local function variables to self variables
            sdk_amt = self.SDKGroupAmount
            
            # create SDK groups based on input amt
            if sdk_amt != 0:
                for x in range(sdk_amt):
                    
                    name = obj+'_SDK0'+str(x+1)+'_GRP'
                    
                    sdk_grp = cmds.group(obj, empty=True, name=name)

                    
                    self.selection = self.selection + [sdk_grp]
                    
                    cmds.parent(sdk_grp, parent_grp)
                    
                    cmds.setAttr(sdk_grp + '.translate', 0, 0, 0)
                    cmds.setAttr(sdk_grp + '.rotate', 0, 0, 0)
                    cmds.setAttr(sdk_grp + '.scale', 1, 1, 1)
        
                    parent_grp = sdk_grp
                    created_grps.append(sdk_grp)
                
            cmds.matchTransform(
                offset_grp,
                obj,
                position=True,
                rotation=True
            )
                
            # Create the control.
            circle_result = cmds.circle(
                center=(0, 0, 0),
                normal=(1, 0, 0),
                radius=self.controlRadius,
                degree=3,
                sections=8,
                constructionHistory=False,
                name=obj + "_CTRL"
            )
            
            ctrl_curve = circle_result[0]
            
            # Parent the control to SDK01 or under the offset group
            # Only if the requested group count is zero
            cmds.parent(ctrl_curve, parent_grp)
            
            # Set all transforms to 0 manually
            cmds.setAttr(ctrl_curve + '.translate', 0, 0, 0)
            cmds.setAttr(ctrl_curve+ '.rotate', 0, 0, 0)
            cmds.setAttr(ctrl_curve + '.scale', 1, 1, 1)
            
            # Get name of the control curve's shape
            shape = cmds.listRelatives(ctrl_curve, shapes = True)[0]

            # Set shape color override
            cmds.setAttr(f"{shape}.overrideEnabled", 1)
            cmds.setAttr(f"{shape}.overrideColor", 18)
            """
                Blue : 18
                Red : 13
                Yellow : 16
                Green : 14
            """

            #Generates chain hierarchy
            if last_ctrl:
                cmds.parent(offset_grp, last_ctrl)

            
            last_ctrl = ctrl_curve
            created_ctrls.append(ctrl_curve)
            
    
            cmds.orientConstraint(ctrl_curve, obj, mo = True)
            cmds.pointConstraint(obj, offset_grp, mo = True)
    
        cmds.select(created_ctrls, r = True)
        return created_ctrls

    def deleteControls(self,*args):
        cmds.delete(self.selection)
        cmds.select(self.temp_selectedJoints)
        self.temp_selectedJoints = []

myWindow = Modular_AutoRigger()


